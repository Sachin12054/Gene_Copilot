"""
backend/tests/test_evidence_edge_cases.py
-----------------------------------------
Edge-case test suite for Evidence Retrieval and Literature Relevance Classification:
- Irrelevant / novel genes (e.g., NONEXISTENT_GENE_XYZ)
- Related genes & pathway partners (e.g., BRIP1 in BRCA1 queries)
- Missing / None abstracts (e.g., title-only citations)
- PMID deduplication
- Unannotated / novel variants and granular status labeling
"""

import os
import sys
import pytest

# Ensure project root is in sys.path
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..")))

from scripts.rag_evidence_retriever import GeneCopilotEvidenceRetriever


@pytest.fixture(scope="module")
def retriever():
    return GeneCopilotEvidenceRetriever()


def test_irrelevant_gene_returns_unannotated(retriever):
    """Querying an unknown or non-existent gene should not hallucinate records and assign UNANNOTATED_OR_NOVEL."""
    bundle = retriever.retrieve_evidence_bundle(
        gene_symbol="NONEXISTENT_GENE_XYZ",
        variant_id_norm="chr99-1000-A-T"
    )
    assert bundle["gene_level_evidence"] == []
    assert bundle["variant_specific_evidence"] == []
    assert bundle["literature_evidence"] == []
    assert bundle["evidence_sufficiency"] == "UNANNOTATED_OR_NOVEL"
    assert bundle["has_conflicting_assertions"] is False
    assert any("Absence of evidence is NEVER evidence of benignity" in c for c in bundle["caveats"])


def test_related_gene_brip1_classification(retriever):
    """
    An article describing BRIP1 (BRCA1-interacting protein) during a BRCA1 query
    must be classified as related_biological_context, NOT as direct_variant_evidence or direct gene-level evidence.
    """
    brip1_article = {
        "pmid": "42863473",
        "title": "Comprehensive functional characterization of BRIP1 missense variants in breast and ovarian cancer",
        "abstract": "BRIP1 interacts with the BRCT domain of BRCA1 in DNA double-strand break repair.",
        "journal": "Am J Hum Genet",
        "publication_year": "2024"
    }

    tier, rationale = retriever.classify_article_relevance(
        article=brip1_article,
        gene_symbol="BRCA1",
        variant_id_norm="chr17-43093215-TAC-T"
    )

    assert tier == "related_biological_context"
    assert "BRIP1" in rationale
    assert "interacting partner" in rationale.lower() or "pathway" in rationale.lower()


def test_missing_abstract_handling(retriever):
    """Articles with None or empty abstracts must be parsed safely without runtime errors."""
    article_no_abstract = {
        "pmid": "42863099",
        "title": "Clinical significance of BRCA1 genomic alterations in hereditary cancer syndromes",
        "abstract": None,
        "journal": "Genet Med",
        "publication_year": "2023"
    }

    tier, rationale = retriever.classify_article_relevance(
        article=article_no_abstract,
        gene_symbol="BRCA1",
        variant_id_norm="chr17-43093215-TAC-T"
    )

    assert tier == "gene_level_evidence"
    assert "BRCA1" in rationale


def test_pmid_deduplication(retriever):
    """Retrieved literature evidence must not contain duplicate PMIDs."""
    # Search BRCA1 literature
    results = retriever.search_pubmed(gene_symbol="BRCA1", max_results=5)
    pmids = [str(r["pmid"]) for r in results]
    assert len(pmids) == len(set(pmids)), f"Found duplicate PMIDs in search results: {pmids}"


def test_granular_evidence_status_labels(retriever):
    """Verifies that evidence sufficiency returns granular status labels rather than binary True/False."""
    # 1. Variant curated in ClinVar
    bundle_brca1 = retriever.retrieve_evidence_bundle(
        gene_symbol="BRCA1",
        variant_id_norm="chr17-43093215-TAC-T",
        rs_id="rs80357906"
    )
    assert bundle_brca1["evidence_sufficiency"] in (
        "VARIANT_CURATED_WITH_LITERATURE",
        "VARIANT_CURATED_NO_LITERATURE",
        "CONFLICTING_ASSERTIONS_PRESENT"
    )

    # 2. Novel variant in known gene (e.g. unknown coordinate in BRCA1)
    bundle_novel_in_known = retriever.retrieve_evidence_bundle(
        gene_symbol="BRCA1",
        variant_id_norm="chr17-99999999-G-A"
    )
    # Has ClinGen gene validity, but no variant-specific ClinVar
    assert bundle_novel_in_known["evidence_sufficiency"] in ("GENE_VALIDITY_ONLY", "UNANNOTATED_OR_NOVEL")
