import os
from fastapi import APIRouter, HTTPException
from backend.app.schemas import EvidenceResponse
from backend.app.storage.repository import get_analysis
from backend.app.services.inference_service import InferenceService
from backend.app.services.evidence_service import EvidenceService

router = APIRouter(prefix="/analyses/{run_id}/variants/{variant_id}/evidence", tags=["Evidence"])

@router.get("", response_model=EvidenceResponse)
def get_variant_evidence(run_id: str, variant_id: str):
    safe_run_id = os.path.basename(run_id)
    record = get_analysis(safe_run_id)
    if not record:
        raise HTTPException(status_code=404, detail=f"Analysis run '{safe_run_id}' not found.")
        
    result_json = record.get("result_json_path")
    if not result_json or not os.path.exists(result_json):
        raise HTTPException(status_code=404, detail="Result data file not found on disk.")
        
    data = InferenceService.load_ranked_results(result_json)
    candidates = data.get("ranked_candidates", [])
    
    target_vid = variant_id.strip()
    match = None
    for c in candidates:
        if c.get("variant_id_norm") == target_vid or c.get("rs_id") == target_vid:
            match = c
            break
            
    if not match:
        raise HTTPException(status_code=404, detail=f"Variant '{target_vid}' not found in analysis run.")
        
    gene = match.get("gene_symbol", "UNKNOWN")
    bundle = EvidenceService.get_evidence_for_variant(
        gene_symbol=gene,
        variant_id_norm=match.get("variant_id_norm"),
        rs_id=match.get("rs_id"),
        consequence=match.get("consequence"),
        model_score=match.get("prioritization_score"),
        shap_features=match.get("top_shap_features")
    )
    
    return EvidenceResponse(**bundle)
