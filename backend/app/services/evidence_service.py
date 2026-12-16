import logging
from typing import Dict, Any, Optional
from backend.app.config import settings
from scripts.rag_evidence_retriever import GeneCopilotEvidenceRetriever

logger = logging.getLogger("evidence_service")

class EvidenceService:
    _retriever: Optional[GeneCopilotEvidenceRetriever] = None

    @classmethod
    def get_retriever(cls) -> GeneCopilotEvidenceRetriever:
        if cls._retriever is None:
            logger.info("Initializing singleton GeneCopilotEvidenceRetriever...")
            cls._retriever = GeneCopilotEvidenceRetriever(
                clingen_path=settings.CLINGEN_CSV,
                clinvar_path=settings.CLINVAR_PARQUET,
                pubmed_cache_path=settings.PUBMED_CACHE_JSON,
                pubmed_sample_path=settings.PUBMED_SAMPLE_JSON
            )
        return cls._retriever

    @classmethod
    def get_evidence_for_variant(
        cls,
        gene_symbol: str,
        variant_id_norm: Optional[str] = None,
        rs_id: Optional[str] = None,
        consequence: Optional[str] = None,
        model_score: Optional[float] = None,
        shap_features: Optional[list] = None
    ) -> Dict[str, Any]:
        retriever = cls.get_retriever()
        bundle = retriever.retrieve_evidence_bundle(
            gene_symbol=gene_symbol,
            variant_id_norm=variant_id_norm,
            rs_id=rs_id,
            consequence=consequence
        )
        summary_md = retriever.generate_grounded_summary(
            evidence_bundle=bundle,
            model_score=model_score,
            shap_features=shap_features
        )
        bundle["grounded_summary_markdown"] = summary_md
        return bundle
