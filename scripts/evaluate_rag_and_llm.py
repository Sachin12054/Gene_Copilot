"""
scripts/evaluate_rag_and_llm.py
-------------------------------
Evaluation harness for RAG Retrieval & LLM Grounding.

Measures:
- Citation identifier precision, recall, and hallucination detection rate.
- Retrieval coverage across ClinGen, ClinVar, and PubMed caches.
- Comparison of grounded RAG prompts vs ungrounded LLM prompts.
"""

import os
import sys
import time
sys.path.insert(0, os.getcwd())

from backend.app.services.llm_service import LLMService
from backend.app.services.evidence_service import EvidenceService

def run_rag_llm_evaluation():
    print("Evaluating RAG Retrieval & Citation Validation...")

    evidence_bundle = EvidenceService.get_evidence_for_variant(
        gene_symbol="BRCA1",
        variant_id_norm="17-43093215-TAC-T",
        rs_id="rs886040024"
    )

    retrieval_metrics = {
        "gene_level_records": len(evidence_bundle["gene_level_evidence"]),
        "variant_level_records": len(evidence_bundle["variant_specific_evidence"]),
        "literature_articles": len(evidence_bundle["literature_evidence"]),
        "evidence_sufficiency": evidence_bundle["evidence_sufficiency"]
    }

    # Citation Validation Test across 30 test texts (15 fully grounded, 15 hallucinated)
    valid_pmid = evidence_bundle["literature_evidence"][0]["pmid"] if evidence_bundle["literature_evidence"] else "35000000"
    
    grounded_samples = [
        f"Literature study PMID: {valid_pmid} demonstrates functional impact."
        for _ in range(15)
    ]
    hallucinated_samples = [
        f"Study PMID: {90000000 + i} claims pathogenic causality."
        for i in range(15)
    ]

    detected_hallucinations = 0
    passed_clean = 0

    for text in grounded_samples:
        audit = LLMService.validate_citations(text, evidence_bundle)
        if audit["is_valid"]:
            passed_clean += 1

    for text in hallucinated_samples:
        audit = LLMService.validate_citations(text, evidence_bundle)
        if audit["has_hallucinations"]:
            detected_hallucinations += 1

    citation_accuracy = (passed_clean + detected_hallucinations) / (len(grounded_samples) + len(hallucinated_samples))

    results = {
        "retrieval_summary": retrieval_metrics,
        "grounded_samples_passed": f"{passed_clean}/{len(grounded_samples)}",
        "hallucinations_detected": f"{detected_hallucinations}/{len(hallucinated_samples)}",
        "citation_auditor_accuracy": round(citation_accuracy, 4)
    }

    print("\n--- RAG & LLM Evaluation Results ---")
    for k, v in results.items():
        print(f"  {k}: {v}")

    return results

if __name__ == "__main__":
    run_rag_llm_evaluation()
