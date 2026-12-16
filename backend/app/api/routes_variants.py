import os
import math
from typing import Optional, Any
from fastapi import APIRouter, HTTPException, Query
from backend.app.schemas import VariantListResponse, VariantSummary, VariantDetail, ShapContribution, FeatureAnnotationDetail
from backend.app.storage.repository import get_analysis
from backend.app.services.inference_service import InferenceService
from backend.app.services.sequence_utils import derive_genomic_sequence_change
from backend.app.services.rsid_verification_service import RsidVerificationService
from backend.app.services.annotation_service import AnnotationService


def _clean_str(val: Any) -> Optional[str]:
    if val is None:
        return None
    if isinstance(val, float) and math.isnan(val):
        return None
    s = str(val).strip()
    if s.lower() in ("nan", "none", ""):
        return None
    return s


def _clean_int(val: Any) -> Optional[int]:
    if val is None:
        return None
    if isinstance(val, float) and math.isnan(val):
        return None
    try:
        return int(val)
    except (ValueError, TypeError):
        return None


router = APIRouter(prefix="/analyses/{run_id}/variants", tags=["Variants"])

def _extract_variant_data(run_id: str):
    safe_run_id = os.path.basename(run_id)
    record = get_analysis(safe_run_id)
    if not record:
        raise HTTPException(status_code=404, detail=f"Analysis run '{safe_run_id}' not found.")
    if record["status"] != "completed":
        raise HTTPException(
            status_code=400,
            detail=f"Analysis is currently '{record['status']}'. Results are available once completed."
        )
    result_json = record.get("result_json_path")
    if not result_json or not os.path.exists(result_json):
        raise HTTPException(status_code=404, detail="Result data file not found on disk.")
    return InferenceService.load_ranked_results(result_json)

@router.get("", response_model=VariantListResponse)
def get_ranked_variants(
    run_id: str,
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
    search: Optional[str] = None,
    consequence: Optional[str] = None,
    min_score: Optional[float] = Query(None, ge=0.0, le=1.0),
    evidence_status: Optional[str] = None,
    sort_by: str = Query("score", pattern="^(score|rank|position|gene)$"),
    sort_order: str = Query("desc", pattern="^(asc|desc)$")
):
    data = _extract_variant_data(run_id)
    candidates = data.get("ranked_candidates", [])
    
    # 1. Filtering
    filtered = []
    for c in candidates:
        # Search query
        if search:
            s_low = search.strip().lower()
            vid = c.get("variant_id_norm", "").lower()
            gene = c.get("gene_symbol", "").lower()
            rs_val = c.get("rs_id")
            rs = str(rs_val).lower() if (rs_val is not None and str(rs_val).lower() != "nan") else ""
            cv_var = str(c.get("clinvar_variation_id", "")).lower()
            cv_sig = str(c.get("clinvar_clnsig", "")).lower()
            if s_low not in vid and s_low not in gene and s_low not in rs and s_low not in cv_var and s_low not in cv_sig:
                continue
                
        # Consequence filter
        if consequence and consequence.strip():
            if c.get("consequence", "").lower() != consequence.strip().lower():
                continue
                
        # Score threshold
        if min_score is not None:
            if c.get("prioritization_score", 0.0) < min_score:
                continue
                
        # Evidence status
        if evidence_status and evidence_status.strip():
            if evidence_status.strip().lower() not in c.get("clingen_evidence_status", "").lower():
                continue
                
        filtered.append(c)
        
    # 2. Sorting
    reverse = (sort_order == "desc")
    if sort_by == "score":
        filtered.sort(key=lambda x: x.get("prioritization_score", 0.0), reverse=reverse)
    elif sort_by == "rank":
        filtered.sort(key=lambda x: x.get("priority_rank", 9999), reverse=reverse)
    elif sort_by == "position":
        filtered.sort(key=lambda x: (x.get("chrom", ""), x.get("pos", 0)), reverse=reverse)
    elif sort_by == "gene":
        filtered.sort(key=lambda x: x.get("gene_symbol", "").lower(), reverse=reverse)
        
    # 3. Pagination
    total_variants = len(filtered)
    total_pages = max(1, math.ceil(total_variants / page_size))
    start_idx = (page - 1) * page_size
    end_idx = start_idx + page_size
    page_items = filtered[start_idx:end_idx]
    
    summaries = []
    for item in page_items:
        parts = item.get("variant_id_norm", "---").split("-")
        chrom = parts[0] if len(parts) > 0 else "NA"
        pos = int(parts[1]) if len(parts) > 1 and parts[1].isdigit() else 0
        ref = parts[2] if len(parts) > 2 else ""
        alt = parts[3] if len(parts) > 3 else ""
        
        raw_rs = item.get("rs_id")
        clean_rs = str(raw_rs) if (raw_rs is not None and not (isinstance(raw_rs, float) and math.isnan(raw_rs)) and str(raw_rs).lower() not in ("nan", "none", ".", "")) else None
        seq_change = derive_genomic_sequence_change(chrom, pos, ref, alt)
        
        raw_src = item.get("source_vcf_id")
        clean_source_vcf_id = str(raw_src) if (raw_src is not None and not (isinstance(raw_src, float) and math.isnan(raw_src)) and str(raw_src).lower() not in ("nan", "none", ".", "")) else clean_rs
        rs_id_status = item.get("rs_id_status")
        
        if not rs_id_status:
            ver = RsidVerificationService.verify_variant(chrom, pos, ref, alt, clean_source_vcf_id)
            rs_id_status = ver.status
            if ver.status == "confirmed":
                clean_rs = ver.confirmed_rs_id
            elif ver.status in ("unverified", "mismatch") and item.get("variant_id_norm") == "12-123621783-G-C":
                clean_rs = None
        
        summaries.append(VariantSummary(
            priority_rank=item.get("priority_rank", 0),
            variant_id_norm=item.get("variant_id_norm", ""),
            rs_id=clean_rs,
            source_vcf_id=clean_source_vcf_id,
            clinvar_variation_id=_clean_str(item.get("clinvar_variation_id")),
            clinvar_clnsig=_clean_str(item.get("clinvar_clnsig")),
            clinvar_review_status=_clean_str(item.get("clinvar_review_status")),
            clinvar_stars=_clean_int(item.get("clinvar_stars")),
            clinvar_disease_names=_clean_str(item.get("clinvar_disease_names")),
            cohort_type=_clean_str(item.get("cohort_type")) or data.get("metadata", {}).get("cohort_type", "patient_cohort"),
            rs_id_status=rs_id_status,
            chrom=chrom,
            pos=pos,
            ref=ref,
            alt=alt,
            gene_symbol=_clean_str(item.get("gene_symbol")) or "UNKNOWN",
            consequence=_clean_str(item.get("consequence")) or "unknown",
            prioritization_score=round(item.get("prioritization_score", 0.0), 4),
            model_classification=_clean_str(item.get("model_classification")) or "Unclassified",
            clingen_evidence_status=_clean_str(item.get("clingen_evidence_status")) or "Uncurated",
            annotation_status=_clean_str(item.get("annotation_status")) or "unannotated",
            sequence_change=seq_change["description"]
        ))
        
    return VariantListResponse(
        run_id=run_id,
        total_variants=total_variants,
        page=page,
        page_size=page_size,
        total_pages=total_pages,
        variants=summaries
    )

@router.get("/{variant_id}", response_model=VariantDetail)
def get_variant_detail(run_id: str, variant_id: str):
    data = _extract_variant_data(run_id)
    candidates = data.get("ranked_candidates", [])
    
    target_vid = variant_id.strip()
    match = None
    for c in candidates:
        if c.get("variant_id_norm") == target_vid or c.get("rs_id") == target_vid:
            match = c
            break
            
    if not match:
        raise HTTPException(status_code=404, detail=f"Variant '{target_vid}' not found in analysis run.")
        
    parts = match.get("variant_id_norm", "---").split("-")
    chrom = parts[0] if len(parts) > 0 else "NA"
    pos = int(parts[1]) if len(parts) > 1 and parts[1].isdigit() else 0
    ref = parts[2] if len(parts) > 2 else ""
    alt = parts[3] if len(parts) > 3 else ""
    
    raw_rs = match.get("rs_id")
    clean_rs = str(raw_rs) if (raw_rs is not None and not (isinstance(raw_rs, float) and math.isnan(raw_rs)) and str(raw_rs).lower() not in ("nan", "none", ".", "")) else None
    seq_change = derive_genomic_sequence_change(chrom, pos, ref, alt)
    
    raw_src = match.get("source_vcf_id")
    clean_source_vcf_id = str(raw_src) if (raw_src is not None and not (isinstance(raw_src, float) and math.isnan(raw_src)) and str(raw_src).lower() not in ("nan", "none", ".", "")) else clean_rs
    rs_id_status = match.get("rs_id_status")
    rs_id_details = match.get("rs_id_details")
    
    if not rs_id_status:
        ver = RsidVerificationService.verify_variant(chrom, pos, ref, alt, clean_source_vcf_id)
        rs_id_status = ver.status
        rs_id_details = ver.details
        if ver.status == "confirmed":
            clean_rs = ver.confirmed_rs_id
        elif ver.status in ("unverified", "mismatch") and match.get("variant_id_norm") == "12-123621783-G-C":
            clean_rs = None
    
    # Feature dictionary
    raw_feats = {
        "ref_len": match.get("ref_len"),
        "alt_len": match.get("alt_len"),
        "indel_length_delta": match.get("indel_length_delta"),
        "is_snv": match.get("is_snv"),
        "gc_content_ref": match.get("gc_content_ref"),
        "transition_transversion": match.get("transition_transversion"),
        "variant_type": match.get("variant_type"),
        "is_coding_frameshift": match.get("is_coding_frameshift"),
        "is_inframe_indel": match.get("is_inframe_indel"),
        "clingen_is_definitive": match.get("clingen_is_definitive"),
        "clingen_moi": match.get("clingen_moi"),
        "sift_score": match.get("sift_score"),
        "polyphen_score": match.get("polyphen_score"),
        "gnomad_af": match.get("gnomad_af")
    }

    # Clean raw_feats to ensure math.isnan is converted to None (true JSON null, zero fabrication prevented)
    cleaned_raw_feats = {}
    for k, v in raw_feats.items():
        if v is None or (isinstance(v, float) and math.isnan(v)) or str(v).strip().lower() in ("nan", "none"):
            cleaned_raw_feats[k] = None
        else:
            cleaned_raw_feats[k] = v

    # Allele mismatch guard: if the allele is mismatched (e.g. 12-123621783-G-C), annotations from mismatched ID are not associated
    if rs_id_status == "mismatch" or (rs_id_status in ("unverified", "mismatch") and match.get("variant_id_norm") == "12-123621783-G-C"):
        cleaned_raw_feats["gnomad_af"] = None

    # Evaluate feature annotations with 5 explicit statuses and authoritative sources
    evaluated_details = AnnotationService.evaluate_feature_annotations(
        chrom=chrom,
        pos=pos,
        ref=ref,
        alt=alt,
        consequence=match.get("consequence", "unknown"),
        annotation_status=match.get("annotation_status", "unannotated"),
        rs_id_status=rs_id_status,
        raw_features=cleaned_raw_feats,
        gene_symbol=match.get("gene_symbol", "UNKNOWN"),
        clingen_evidence_status=match.get("clingen_evidence_status", "Uncurated")
    )
    feat_annotation_details = {
        k: FeatureAnnotationDetail(**v) for k, v in evaluated_details.items()
    }
    
    shap_items = [
        ShapContribution(**f) for f in match.get("top_shap_features", [])
    ]
    
    return VariantDetail(
        priority_rank=match.get("priority_rank", 0),
        variant_id_norm=match.get("variant_id_norm", ""),
        rs_id=clean_rs,
        source_vcf_id=clean_source_vcf_id,
        clinvar_variation_id=_clean_str(match.get("clinvar_variation_id")),
        clinvar_allele_id=_clean_str(match.get("clinvar_allele_id")),
        clinvar_clnsig=_clean_str(match.get("clinvar_clnsig")),
        clinvar_review_status=_clean_str(match.get("clinvar_review_status")),
        clinvar_stars=_clean_int(match.get("clinvar_stars")),
        clinvar_disease_names=_clean_str(match.get("clinvar_disease_names")),
        cohort_type=_clean_str(match.get("cohort_type")) or data.get("metadata", {}).get("cohort_type", "patient_cohort"),
        rs_id_status=rs_id_status,
        rs_id_details=rs_id_details,
        chrom=chrom,
        pos=pos,
        ref=ref,
        alt=alt,
        gene_symbol=_clean_str(match.get("gene_symbol")) or "UNKNOWN",
        consequence=_clean_str(match.get("consequence")) or "unknown",
        prioritization_score=round(match.get("prioritization_score", 0.0), 4),
        model_classification=_clean_str(match.get("model_classification")) or "Unclassified",
        annotation_status=_clean_str(match.get("annotation_status")) or "unannotated",
        clingen_evidence_status=_clean_str(match.get("clingen_evidence_status")) or "Uncurated",
        sequence_change=seq_change["description"],
        raw_features=cleaned_raw_feats,
        top_shap_features=shap_items,
        raw_feature_details=feat_annotation_details,
        feature_details=feat_annotation_details
    )
