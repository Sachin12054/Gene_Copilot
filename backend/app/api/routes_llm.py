"""
backend/app/api/routes_llm.py
------------------------------
Endpoints for LLM status, model selection, variant explanations, and conflict analysis.
Exclusively uses local OllamaProvider. MockLLMProvider has been removed.
"""

import os
import logging
from fastapi import APIRouter, HTTPException
from backend.app.storage.repository import get_analysis
from backend.app.services.inference_service import InferenceService
from backend.app.services.evidence_service import EvidenceService
from backend.app.services.conflict_service import ConflictAnalysisService
from backend.app.services.llm_service import (
    LLMService, OllamaConnectionError, OllamaModelNotFoundError,
    OllamaTimeoutError, OllamaExecutionError
)
from backend.app.schemas import ExplanationResponse, ConflictReport, SelectModelRequest

logger = logging.getLogger("genecopilot_app.routes_llm")

# Router for variant-specific operations: /api/analyses/{run_id}/variants/{variant_id}
router = APIRouter(prefix="/analyses/{run_id}/variants/{variant_id}", tags=["LLM & Explanations"])

# Router for general LLM operations: /api/llm
llm_management_router = APIRouter(prefix="/llm", tags=["LLM Management"])


@llm_management_router.get("/status")
def get_llm_status(probe: bool = False):
    """Reports Ollama connectivity, installed models, and active model status."""
    return LLMService.get_status(probe=probe)


@llm_management_router.post("/probe")
@llm_management_router.get("/probe")
def probe_llm():
    """Executes a live generation probe on the active model to confirm inference readiness."""
    LLMService.probe_generation(force=True)
    return LLMService.get_status()


@llm_management_router.get("/models")
def get_available_models():
    """Lists all models installed in the local Ollama instance and the active model."""
    status = LLMService.get_status()
    return {
        "installed_models": status.get("installed_models", []),
        "selected_model": status.get("selected_model", ""),
        "is_connected": status.get("is_connected", False),
        "generation_ready": status.get("generation_ready", False),
        "status": status.get("status", "unavailable")
    }


@llm_management_router.post("/select-model")
def select_model(payload: SelectModelRequest):
    """Dynamically switches the active Ollama model after validating local installation."""
    try:
        updated_status = LLMService.select_model(payload.model_name)
        return updated_status
    except (ValueError, OllamaModelNotFoundError) as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to update model: {str(e)}")


@router.post("/explanation", response_model=ExplanationResponse)
def generate_variant_explanation(run_id: str, variant_id: str):
    """
    Generates a structured, evidence-grounded scientific explanation for the variant using local Ollama.
    Audits cited identifiers against retrieved evidence.
    Never falls back to a mock template; raises clear errors if Ollama is unavailable.
    """
    safe_run_id = os.path.basename(run_id)
    record = get_analysis(safe_run_id)
    if not record:
        raise HTTPException(status_code=404, detail=f"Analysis run '{safe_run_id}' not found.")

    result_json = record.get("result_json_path")
    if not result_json or not os.path.exists(result_json):
        raise HTTPException(status_code=404, detail="Analysis results not found on disk.")

    candidates = InferenceService.load_prioritized_results(result_json)

    # Locate candidate record
    target_vid = variant_id.strip()
    match = None
    for c in candidates:
        if c.get("variant_id_norm") == target_vid or c.get("rs_id") == target_vid:
            match = c
            break

    if not match:
        raise HTTPException(status_code=404, detail=f"Variant '{target_vid}' not found in analysis run.")

    # Retrieve evidence bundle
    gene_symbol = match.get("gene_symbol", "UNKNOWN")
    evidence_bundle = EvidenceService.get_evidence_for_variant(
        gene_symbol=gene_symbol,
        variant_id_norm=match.get("variant_id_norm"),
        rs_id=match.get("rs_id"),
        consequence=match.get("consequence"),
        model_score=match.get("prioritization_score"),
        shap_features=match.get("top_shap_features")
    )

    # Analyze conflicts
    conflict_report = ConflictAnalysisService.analyze_variant_conflicts(
        evidence_bundle.get("variant_specific_evidence", []),
        raw_clinical_significance=match.get("model_classification"),
        review_status=match.get("clingen_evidence_status")
    )

    # Execute real Ollama inference
    try:
        explanation_res = LLMService.generate_explanation(
            variant_detail=match,
            evidence_bundle=evidence_bundle,
            conflict_report=conflict_report
        )
    except (OllamaConnectionError, OllamaModelNotFoundError) as e:
        logger.error(f"Ollama unavailable or model missing: {e}")
        raise HTTPException(status_code=503, detail=str(e))
    except OllamaTimeoutError as e:
        logger.error(f"Ollama generation timed out: {e}")
        raise HTTPException(
            status_code=504,
            detail=f"{str(e)} Please retry or select a faster model from the LLM Backend dropdown."
        )
    except OllamaExecutionError as e:
        logger.error(f"Ollama execution failed: {e}")
        raise HTTPException(
            status_code=502,
            detail=f"{str(e)} Please retry generation or switch models."
        )
    except Exception as e:
        logger.error(f"Unexpected explanation generation error: {e}")
        raise HTTPException(status_code=500, detail=f"AI generation failed: {str(e)}")

    return ExplanationResponse(**explanation_res)


@router.get("/conflicts", response_model=ConflictReport)
def get_variant_conflict_report(run_id: str, variant_id: str):
    """
    Evaluates classification discordance across ClinVar submissions and assertions.
    """
    safe_run_id = os.path.basename(run_id)
    record = get_analysis(safe_run_id)
    if not record:
        raise HTTPException(status_code=404, detail=f"Analysis run '{safe_run_id}' not found.")

    result_json = record.get("result_json_path")
    if not result_json or not os.path.exists(result_json):
        raise HTTPException(status_code=404, detail="Analysis results not found on disk.")

    candidates = InferenceService.load_prioritized_results(result_json)
    target_vid = variant_id.strip()
    match = next((c for c in candidates if c.get("variant_id_norm") == target_vid or c.get("rs_id") == target_vid), None)
    if not match:
        raise HTTPException(status_code=404, detail=f"Variant '{target_vid}' not found.")

    evidence_bundle = EvidenceService.get_evidence_for_variant(
        gene_symbol=match.get("gene_symbol", "UNKNOWN"),
        variant_id_norm=match.get("variant_id_norm"),
        rs_id=match.get("rs_id")
    )

    conflict_data = ConflictAnalysisService.analyze_variant_conflicts(
        evidence_bundle.get("variant_specific_evidence", []),
        raw_clinical_significance=match.get("model_classification"),
        review_status=match.get("clingen_evidence_status")
    )

    return ConflictReport(**conflict_data)
