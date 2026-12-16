import os
import uuid
import shutil
import gzip
from fastapi import APIRouter, UploadFile, File, Form, HTTPException, Query
from backend.app.config import settings
from backend.app.schemas import AnalysisCreateResponse, AnalysisRunSummary, AnalysisListResponse
from backend.app.storage.repository import (
    create_analysis, get_analysis, list_analyses, count_analyses, get_dashboard_stats
)
from backend.app.services.inference_service import InferenceService
from backend.app.services.job_service import submit_analysis_job

router = APIRouter(prefix="/analyses", tags=["Analyses"])

@router.get("/stats", response_model=dict)
def get_stats():
    return get_dashboard_stats()

import json

def _enrich_run_summary(record: dict) -> AnalysisRunSummary:
    r_dict = dict(record)
    cohort_type = "patient_cohort"
    res_path = r_dict.get("result_json_path")
    if res_path and os.path.exists(res_path):
        try:
            with open(res_path, "r", encoding="utf-8") as f:
                meta = json.load(f).get("metadata", {})
                cohort_type = meta.get("cohort_type", "patient_cohort")
        except Exception:
            pass
    r_dict["cohort_type"] = cohort_type
    return AnalysisRunSummary(**r_dict)

@router.get("", response_model=AnalysisListResponse)
def list_analysis_runs(
    limit: int = Query(20, ge=1, le=100),
    offset: int = Query(0, ge=0)
):
    total = count_analyses()
    rows = list_analyses(limit=limit, offset=offset)
    runs = [_enrich_run_summary(r) for r in rows]
    return AnalysisListResponse(total=total, runs=runs)

@router.post("", response_model=AnalysisCreateResponse)
async def submit_analysis(
    file: UploadFile = File(...),
    assembly: str = Form("GRCh38")
):
    # 1. Validate filename and sanitize
    raw_filename = file.filename or "uploaded.vcf"
    safe_filename = os.path.basename(raw_filename).replace("..", "").replace("/", "").replace("\\", "")
    
    if not (safe_filename.endswith(".vcf") or safe_filename.endswith(".vcf.gz")):
        raise HTTPException(
            status_code=400,
            detail="Invalid file format. Only .vcf and .vcf.gz files (GRCh38 reference) are accepted."
        )
        
    if assembly not in settings.ALLOWED_ASSEMBLIES:
        raise HTTPException(
            status_code=400,
            detail=f"Incompatible assembly '{assembly}'. GeneCopilot AI requires GRCh38/hg38."
        )
        
    run_id = f"run_{uuid.uuid4().hex[:12]}"
    run_dir = os.path.join(settings.ANALYSES_DIR, run_id)
    os.makedirs(run_dir, exist_ok=True)
    
    saved_vcf_path = os.path.join(run_dir, safe_filename)
    
    # 2. Stream file and enforce max upload size (200 MiB)
    file_size = 0
    try:
        with open(saved_vcf_path, "wb") as buffer:
            while chunk := await file.read(1024 * 1024):  # 1MB chunks
                file_size += len(chunk)
                if file_size > settings.MAX_UPLOAD_SIZE_BYTES:
                    buffer.close()
                    shutil.rmtree(run_dir, ignore_errors=True)
                    raise HTTPException(
                        status_code=413,
                        detail=f"File exceeds maximum upload size of {settings.MAX_UPLOAD_SIZE_BYTES // (1024*1024)} MiB."
                    )
                buffer.write(chunk)
    except HTTPException:
        raise
    except Exception as e:
        shutil.rmtree(run_dir, ignore_errors=True)
        raise HTTPException(status_code=500, detail=f"Failed to save upload: {str(e)}")
        
    # 2b. Stream-decompress .vcf.gz archives with decompressed size protection
    effective_vcf_path = saved_vcf_path
    if safe_filename.endswith(".vcf.gz") or safe_filename.endswith(".gz"):
        uncompressed_filename = safe_filename[:-3]
        if not uncompressed_filename.endswith(".vcf"):
            uncompressed_filename += ".vcf"
        decompressed_vcf_path = os.path.join(run_dir, uncompressed_filename)
        decompressed_size = 0
        try:
            with gzip.open(saved_vcf_path, "rb") as gz_in, open(decompressed_vcf_path, "wb") as out_f:
                while chunk := gz_in.read(1024 * 1024):  # 1MB chunks
                    decompressed_size += len(chunk)
                    if decompressed_size > settings.MAX_DECOMPRESSED_SIZE_BYTES:
                        out_f.close()
                        shutil.rmtree(run_dir, ignore_errors=True)
                        raise HTTPException(
                            status_code=413,
                            detail=(
                                f"Decompressed file size exceeds safety ceiling of "
                                f"{settings.MAX_DECOMPRESSED_SIZE_BYTES // (1024*1024)} MiB."
                            )
                        )
                    out_f.write(chunk)
            if os.path.exists(saved_vcf_path):
                os.remove(saved_vcf_path)
            effective_vcf_path = decompressed_vcf_path
        except HTTPException:
            raise
        except gzip.BadGzipFile:
            shutil.rmtree(run_dir, ignore_errors=True)
            raise HTTPException(status_code=400, detail="Corrupted gzip file: not in valid gzip format.")
        except Exception as e:
            shutil.rmtree(run_dir, ignore_errors=True)
            raise HTTPException(status_code=400, detail=f"Failed to decompress VCF archive: {str(e)}")

    # 3. Synchronous pre-flight validation of VCF header and variant count limit
    try:
        InferenceService.validate_vcf(effective_vcf_path, user_assembly=assembly)
    except ValueError as e:
        shutil.rmtree(run_dir, ignore_errors=True)
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        shutil.rmtree(run_dir, ignore_errors=True)
        raise HTTPException(status_code=400, detail=f"VCF validation failed: {str(e)}")
        
    # 4. Record run in SQLite
    run_record = create_analysis(
        run_id=run_id,
        filename=safe_filename,
        file_size_bytes=file_size,
        assembly=assembly
    )
    
    # 5. Dispatch background worker
    submit_analysis_job(
        run_id=run_id,
        vcf_path=effective_vcf_path,
        output_dir=run_dir,
        assembly=assembly
    )
    
    return AnalysisCreateResponse(
        run_id=run_id,
        filename=safe_filename,
        file_size_bytes=file_size,
        assembly=assembly,
        status="queued",
        created_at=run_record["created_at"],
        message="VCF validated and submitted for prioritization."
    )

@router.get("/{run_id}", response_model=AnalysisRunSummary)
def get_analysis_status(run_id: str):
    # Sanitize run_id against path traversal
    safe_run_id = os.path.basename(run_id)
    record = get_analysis(safe_run_id)
    if not record:
        raise HTTPException(status_code=404, detail=f"Analysis run '{safe_run_id}' not found.")
    return _enrich_run_summary(record)
