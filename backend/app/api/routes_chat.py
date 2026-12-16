"""
backend/app/api/routes_chat.py
-------------------------------
Endpoints for conversational research chat assistant with session isolation.
"""

import os
from fastapi import APIRouter, HTTPException
from typing import Optional, List, Dict
from backend.app.storage.repository import get_analysis
from backend.app.services.inference_service import InferenceService
from backend.app.services.evidence_service import EvidenceService
from backend.app.services.conflict_service import ConflictAnalysisService
from backend.app.services.chat_service import ChatAssistantService
from backend.app.schemas import ChatMessageRequest, ChatMessageResponse

router = APIRouter(prefix="/analyses/{run_id}/chat", tags=["Research Chat"])


@router.post("", response_model=ChatMessageResponse)
def send_chat_message(run_id: str, payload: ChatMessageRequest):
    """
    Submits a conversational research query regarding an analysis run or variant.
    Injects grounded context, audits citations, and isolates sessions.
    """
    safe_run_id = os.path.basename(run_id)
    record = get_analysis(safe_run_id)
    if not record:
        raise HTTPException(status_code=404, detail=f"Analysis run '{safe_run_id}' not found.")

    variant_detail = None
    evidence_bundle = None
    conflict_report = None

    # If scoped to a specific variant, fetch its context
    if payload.variant_id:
        result_json = record.get("result_json_path")
        if result_json and os.path.exists(result_json):
            candidates = InferenceService.load_prioritized_results(result_json)
            v_match = next((c for c in candidates if c.get("variant_id_norm") == payload.variant_id or c.get("rs_id") == payload.variant_id), None)
            if v_match:
                variant_detail = v_match
                evidence_bundle = EvidenceService.get_evidence_for_variant(
                    gene_symbol=v_match.get("gene_symbol", "UNKNOWN"),
                    variant_id_norm=v_match.get("variant_id_norm"),
                    rs_id=v_match.get("rs_id")
                )
                conflict_report = ConflictAnalysisService.analyze_variant_conflicts(
                    evidence_bundle.get("variant_specific_evidence", []),
                    raw_clinical_significance=v_match.get("model_classification"),
                    review_status=v_match.get("clingen_evidence_status")
                )

    try:
        res = ChatAssistantService.send_message(
            run_id=safe_run_id,
            user_message=payload.message,
            variant_detail=variant_detail,
            evidence_bundle=evidence_bundle,
            conflict_report=conflict_report,
            variant_id=payload.variant_id
        )
        return ChatMessageResponse(**res)
    except Exception as e:
        raise HTTPException(status_code=503, detail=str(e))


@router.get("/history")
def get_chat_history(run_id: str, variant_id: Optional[str] = None):
    """
    Retrieves the conversation history for a given analysis session.
    """
    safe_run_id = os.path.basename(run_id)
    return ChatAssistantService.get_history(safe_run_id, variant_id)


@router.delete("/history")
def clear_chat_history(run_id: str, variant_id: Optional[str] = None):
    """
    Clears the conversation session.
    """
    safe_run_id = os.path.basename(run_id)
    ChatAssistantService.clear_history(safe_run_id, variant_id)
    return {"status": "cleared", "run_id": safe_run_id, "variant_id": variant_id}
