"""
backend/tests/test_validation_audit.py
---------------------------------------
Automated scientific validation audit tests covering:
1. Programmatic genomic sequence change derivation (deletions, insertions, transitions, transversions).
2. BRCA1 frameshift deletion (17-43093215-TAC-T) exact biological interpretation (2 bp deletion of AC, NOT substitution).
3. Grounded LLM prompt safety rules and derived sequence change inclusion.
4. Results table 8-column data integrity and zero positional shift for all 10 prioritized variants.
5. Ollama probe status and timestamp reporting.
"""

import os
import glob
import pytest
from backend.app.services.sequence_utils import derive_genomic_sequence_change
from backend.app.services.llm_service import LLMService, BaseLLMProvider
from backend.app.services.inference_service import InferenceService
from backend.app.api.routes_variants import derive_genomic_sequence_change as api_derive_change


def test_derive_genomic_sequence_change_brca1_deletion():
    """
    Priority 2 requirement:
    For 17-43093215-TAC-T (rs886040024): The variant is a 2 bp deletion of AC
    relative to reference TAC (REF=TAC, ALT=T), NOT a substitution of T for C.
    """
    res = derive_genomic_sequence_change(17, 43093215, "TAC", "T")
    assert res["event_type"] == "deletion"
    assert res["change_length"] == -2
    assert "Deletion of 2 bp ('AC')" in res["description"]
    assert "pos 43093216-43093217" in res["description"]
    assert res["ref"] == "TAC"
    assert res["alt"] == "T"
    assert "substitution" not in res["description"].lower()


def test_derive_genomic_sequence_change_snv_transition():
    # C > T transition at 17:76540193 (PRCD stop_gained)
    res = derive_genomic_sequence_change("17", 76540193, "C", "T")
    assert res["event_type"] == "single_nucleotide_substitution"
    assert res["subtype"] == "transition"
    assert res["change_length"] == 1
    assert "C>T transition" in res["description"]


def test_derive_genomic_sequence_change_snv_transversion():
    # G > T transversion at 20:58909994 (GNAS missense)
    res = derive_genomic_sequence_change(20, 58909994, "G", "T")
    assert res["event_type"] == "single_nucleotide_substitution"
    assert res["subtype"] == "transversion"
    assert res["change_length"] == 1
    assert "G>T transversion" in res["description"]


def test_derive_genomic_sequence_change_insertion():
    # Insertion of 2 bp (GC) after pos 1000: REF=A, ALT=AGC
    res = derive_genomic_sequence_change(1, 1000, "A", "AGC")
    assert res["event_type"] == "insertion"
    assert res["change_length"] == 2
    assert "Insertion of 2 bp ('GC')" in res["description"]


def test_derive_genomic_sequence_change_complex_mnv():
    res = derive_genomic_sequence_change("2", 500, "AT", "CG")
    assert res["event_type"] == "complex_substitution"
    assert "Multi-nucleotide substitution" in res["description"]


def test_grounded_prompt_includes_derived_sequence_change_and_rules():
    """
    Priority 2 & 4 requirements:
    Verify grounded prompt accurately incorporates the derived sequence change
    and explicitly includes the 12 scientific safety guidelines.
    """
    variant_detail = {
        "variant_id_norm": "17-43093215-TAC-T",
        "chrom": "17",
        "pos": 43093215,
        "ref": "TAC",
        "alt": "T",
        "gene_symbol": "BRCA1",
        "consequence": "frameshift_variant",
        "rs_id": "rs886040024",
        "prioritization_score": 0.8518,
        "raw_features": {
            "cadd_phred": 34.0,
            "gnomad_af": None,
            "is_snv": 0
        },
        "top_shap_features": [
            {"feature": "cadd_phred", "feature_value": 34.0, "shap_log_odds": 1.25, "interpretation": "High CADD pathogenicity score"}
        ]
    }
    evidence_bundle = {
        "gene_level_evidence": [
            {"disease_label": "Hereditary breast and ovarian cancer", "mondo_id": "MONDO:0001087", "classification": "Definitive", "expert_panel": "Hereditary Cancer Panel"}
        ],
        "variant_specific_evidence": [
            {"clinical_significance": "Pathogenic", "stars": 3, "review_status": "reviewed by expert panel"}
        ],
        "literature_evidence": [
            {"pmid": "12345678", "title": "BRCA1 frameshift mutations", "journal": "Nature Genetics", "publication_year": "2020", "relevance_tier": "direct_variant_evidence", "relevance_rationale": "Direct variant description"}
        ]
    }
    conflict_report = {
        "conflict_type": "concordant",
        "severity": "none",
        "summary": "Variant has concordant pathogenic classifications in ClinVar with no clinical disagreement."
    }

    sys_p, user_p = LLMService.build_grounded_prompt(variant_detail, evidence_bundle, conflict_report)

    # Verify Derived Sequence Change is in prompt
    assert "Derived Sequence Change: Deletion of 2 bp ('AC')" in user_p
    assert "Reference Allele (REF): TAC" in user_p
    assert "Alternate Allele (ALT): T" in user_p
    assert "Genome Assembly: GRCh38" in user_p

    # Verify Safety Guidelines in system prompt
    assert "ACCURATE MOLECULAR SEQUENCE CHANGE" in sys_p
    assert "NEVER describe them as single nucleotide substitutions" in sys_p
    assert "IN SILICO RANKING SCORE VS CLINICAL PROBABILITY" in sys_p
    assert "SHAP EXPLAINABILITY VS BIOLOGICAL CAUSALITY" in sys_p
    assert "CLINICAL CONSENSUS VS GENE VALIDITY" in sys_p
    assert "ALLELE IDENTITY VERIFICATION" in sys_p
    assert "LITERATURE EVIDENCE TIERS" in sys_p
    assert "NO FALSE COLLECTIVE CITATION CLAIMS" in sys_p
    assert "PRESERVE TRUE NULLS" in sys_p


def test_10_variant_table_mapping_integrity():
    """
    Priority 1 requirement:
    Verify that the prioritized variant results have 8 distinct columns
    and zero positional shifting across all 10 variants.
    """
    results_pattern = os.path.join("data", "analyses", "run_*", "*_prioritized.json")
    matches = glob.glob(results_pattern)
    assert len(matches) > 0, "At least one analysis run with *_prioritized.json must exist in data/analyses/"

    latest_json = sorted(matches, key=os.path.getmtime)[-1]
    candidates = InferenceService.load_prioritized_results(latest_json)
    assert len(candidates) >= 10, f"Expected at least 10 variants, found {len(candidates)}"

    for rank_idx, c in enumerate(candidates[:10], start=1):
        # 1. Rank
        rank = c.get("priority_rank")
        assert rank == rank_idx, f"Row {rank_idx} priority_rank mismatch: {rank}"

        # 2. Variant ID (GRCh38)
        vid = c.get("variant_id_norm")
        assert vid and "-" in vid, f"Row {rank_idx} invalid variant_id_norm: {vid}"
        parts = vid.split("-")
        assert len(parts) == 4, f"Row {rank_idx} variant_id_norm not 4-part: {vid}"

        # 3. dbSNP rsID (should be None or valid rsID, not nan or empty string)
        raw_rs = c.get("rs_id")
        clean_rs = str(raw_rs) if (raw_rs is not None and str(raw_rs).lower() not in ("nan", "none", ".", "")) else None
        if clean_rs is not None:
            assert clean_rs.startswith("rs"), f"Row {rank_idx} rsID does not start with rs: {clean_rs}"

        # 4. Gene Symbol
        gene = c.get("gene_symbol")
        assert gene and gene != "", f"Row {rank_idx} missing gene_symbol"

        # 5. Consequence
        consequence = c.get("consequence")
        assert consequence and consequence != "", f"Row {rank_idx} missing consequence"

        # 6. Prioritization Score
        score = c.get("prioritization_score")
        assert isinstance(score, (int, float)) and 0.0 <= score <= 1.0, f"Row {rank_idx} invalid score: {score}"

        # 7. ClinGen Validity
        clingen_status = c.get("clingen_evidence_status")
        assert clingen_status is not None, f"Row {rank_idx} missing clingen_evidence_status"

        # 8. Derived Sequence Change
        chrom, pos, ref, alt = parts[0], parts[1], parts[2], parts[3]
        seq_change = api_derive_change(chrom, pos, ref, alt)
        assert seq_change["event_type"] in ["single_nucleotide_substitution", "deletion", "insertion", "complex_substitution"]
        assert len(seq_change["description"]) > 0


def test_llm_status_response_schema():
    """
    Priority 3 requirement:
    Verify LLMService.get_status includes probe timestamp and latency fields.
    """
    status = LLMService.get_status()
    assert "provider" in status
    assert "is_connected" in status
    assert "is_available" in status
    assert "selected_model" in status
    assert "status" in status
    assert "probe_status" in status
    assert "probe_latency_ms" in status
    assert "last_probe_time" in status
    assert "probe_timestamp" in status


def test_shap_neutral_explanation_deduplication():
    """
    Priority 3 requirement:
    Neutral non-SNV explanation must appear strictly once, without repeating
    in adjacent sentences or on unrelated features like gc_content_ref.
    """
    variant_detail = {
        "variant_id_norm": "17-43093215-TAC-T",
        "chrom": "17",
        "pos": 43093215,
        "ref": "TAC",
        "alt": "T",
        "gene_symbol": "BRCA1",
        "consequence": "frameshift_variant",
        "prioritization_score": 0.8518
    }
    evidence_bundle = {
        "gene_level_evidence": [],
        "variant_specific_evidence": [],
        "literature_evidence": []
    }
    conflict_report = {
        "conflict_type": "CONSENSUS_REACHED",
        "severity": "NONE",
        "summary": "Established consensus.",
        "total_records_analyzed": 1
    }

    class MockProvider(BaseLLMProvider):
        def get_provider_name(self):
            return "Mock Provider"
        def generate(self, system_prompt, user_prompt, temperature=0.1):
            return (
                "### 2. XGBoost Prioritization & SHAP Drivers\n"
                "Prioritization Score: 0.8518.\n"
                "For this prediction, the non-SNV feature contributes positively to the model output. "
                "This reflects a learned association in the training data and is not evidence of biological causality. "
                "For this prediction, the non-SNV feature contributes positively to the model output. "
                "This reflects a learned association in the training data and is not evidence of biological causality.\n"
                "- gc_content_ref: 0.42. For this prediction, the non-SNV feature contributes positively to the model output. This reflects a learned association in the training data and is not evidence of biological causality.\n"
                "### 6. Clinical Discrepancy & Uncertainty Analysis\n"
                "No classification conflicts were detected across available records.\n"
            )

    original_provider = LLMService.get_provider()
    try:
        LLMService.set_provider(MockProvider())
        result = LLMService.generate_explanation(variant_detail, evidence_bundle, conflict_report)
        md = result["explanation_markdown"]

        # Deduplication check: the neutral sentence should appear exactly ONCE
        phrase = "For this prediction, the non-SNV feature contributes positively to the model output. This reflects a learned association in the training data and is not evidence of biological causality"
        assert md.count(phrase) == 1, f"Expected 1 occurrence of neutral non-SNV phrasing, found {md.count(phrase)}"

        # gc_content_ref should not have non-SNV phrasing attached
        assert "gc_content_ref: 0.42. For this prediction" not in md

        # Discrepancy check: when total_records_analyzed < 2, naive phrase must be replaced with polished wording
        assert "No classification conflicts were detected" not in md
        assert "A Pathogenic / Likely Pathogenic consensus is reported in the available aggregated ClinVar record." in md
        assert "The available records are insufficient to independently establish whether conflicting variant-level submissions exist." in md
    finally:
        LLMService.set_provider(original_provider)


def test_discrepancy_section_multiple_records_conditional():
    """
    Requirement 2:
    When multiple variant-matched submissions are available, report their observed classifications
    and disagreement status instead of using the single-record wording.
    """
    variant_detail = {
        "variant_id_norm": "17-43093215-TAC-T",
        "chrom": "17",
        "pos": 43093215,
        "ref": "TAC",
        "alt": "T",
        "gene_symbol": "BRCA1",
        "consequence": "frameshift_variant",
        "prioritization_score": 0.8518
    }
    evidence_bundle = {
        "gene_level_evidence": [],
        "variant_specific_evidence": [
            {"clinical_significance": "Pathogenic", "stars": 2},
            {"clinical_significance": "Likely pathogenic", "stars": 1}
        ],
        "literature_evidence": []
    }
    conflict_report = {
        "conflict_type": "CONSENSUS_REACHED",
        "has_conflict": False,
        "severity": "NONE",
        "summary": "No classification conflict detected across available records (pathogenic).",
        "distinct_categories": ["pathogenic"],
        "total_records_analyzed": 2
    }

    class MockMultiRecordProvider(BaseLLMProvider):
        def get_provider_name(self):
            return "Mock Multi Provider"
        def generate(self, system_prompt, user_prompt, temperature=0.1):
            return (
                "**1. Molecular & Sequence Summary**\n"
                "Summary.\n"
                "**6. Clinical Discrepancy & Uncertainty Analysis**\n"
                "Observed classifications across 2 submissions: pathogenic. Submissions demonstrate concordant classification across independent submitters.\n"
                "**7. Research-Use Limitations**\n"
                "Disclaimer.\n"
            )

    original_provider = LLMService.get_provider()
    try:
        LLMService.set_provider(MockMultiRecordProvider())
        result = LLMService.generate_explanation(variant_detail, evidence_bundle, conflict_report)
        md = result["explanation_markdown"]

        # Ensure single-record wording is NOT present
        assert "The available records are insufficient to independently establish whether conflicting variant-level submissions exist" not in md
        # Ensure multi-record report is present
        assert "Observed classifications across 2 submissions" in md
    finally:
        LLMService.set_provider(original_provider)


def test_clinvar_provenance_display_when_confirmed():
    """
    Priority 2 requirement:
    Display ClinVar Variation ID 266248, Allele ID 261849, genome assembly GRCh38,
    and normalized allele 17-43093215-TAC-T when the source record confirms those fields.
    """
    variant_detail = {
        "variant_id_norm": "17-43093215-TAC-T",
        "chrom": "17",
        "pos": 43093215,
        "ref": "TAC",
        "alt": "T",
        "gene_symbol": "BRCA1",
        "consequence": "frameshift_variant",
        "prioritization_score": 0.8518
    }
    evidence_bundle = {
        "gene_level_evidence": [],
        "variant_specific_evidence": [{
            "variation_id": "266248",
            "allele_id": "261849",
            "genome_assembly": "GRCh38",
            "variant_id_norm": "17-43093215-TAC-T",
            "exact_allele_verified": True,
            "clinical_significance": "Pathogenic / Likely Pathogenic",
            "stars": 3,
            "review_status": "reviewed by expert panel"
        }],
        "literature_evidence": []
    }
    conflict_report = {
        "conflict_type": "CONSENSUS_REACHED",
        "severity": "NONE",
        "summary": "Established consensus.",
        "total_records_analyzed": 1
    }

    class MockClinVarProvider(BaseLLMProvider):
        def get_provider_name(self):
            return "Mock ClinVar Provider"
        def generate(self, system_prompt, user_prompt, temperature=0.1):
            return (
                "### 4. Variant-Specific Consensus\n"
                "ClinVar classifies this variant as Pathogenic / Likely Pathogenic.\n"
                "### 6. Clinical Discrepancy & Uncertainty Analysis\n"
                "Conflict status could not be independently established from the available variant-level records.\n"
            )

    original_provider = LLMService.get_provider()
    try:
        LLMService.set_provider(MockClinVarProvider())
        result = LLMService.generate_explanation(variant_detail, evidence_bundle, conflict_report)
        md = result["explanation_markdown"]

        assert "266248" in md
        assert "261849" in md
        assert "GRCh38" in md
        assert "17-43093215-TAC-T" in md
        assert "Exact-allele verification: Confirmed" in md
    finally:
        LLMService.set_provider(original_provider)


def test_molecular_consequence_wording_transformation():
    """
    Requirement 1:
    Change "This results in a frameshift variant within BRCA1" to
    "This variant is annotated as a frameshift variant in BRCA1"
    unless the transcript-specific consequence has been independently verified.
    """
    variant_detail = {
        "variant_id_norm": "17-43093215-TAC-T",
        "chrom": "17",
        "pos": 43093215,
        "ref": "TAC",
        "alt": "T",
        "gene_symbol": "BRCA1",
        "consequence": "frameshift_variant",
        "prioritization_score": 0.8518
    }
    evidence_bundle = {"gene_level_evidence": [], "variant_specific_evidence": [], "literature_evidence": []}
    conflict_report = {"conflict_type": "CONSENSUS_REACHED", "severity": "NONE", "summary": "Consensus", "total_records_analyzed": 1}

    class MockConsequenceProvider(BaseLLMProvider):
        def get_provider_name(self):
            return "Mock Consequence Provider"
        def generate(self, system_prompt, user_prompt, temperature=0.1):
            return (
                "**1. Molecular & Sequence Summary**\n"
                "The variant is a deletion of 2 base pairs ('AC') relative to the reference allele 'TAC' at genomic position chr17:43093215 in GRCh38. "
                "This results in a frameshift variant within the BRCA1 gene.\n"
                "**7. Research-Use Limitations**\n"
                "Basic disclaimer.\n"
            )

    original_provider = LLMService.get_provider()
    try:
        LLMService.set_provider(MockConsequenceProvider())
        result = LLMService.generate_explanation(variant_detail, evidence_bundle, conflict_report)
        md = result["explanation_markdown"]

        assert "This variant is annotated as a frameshift variant in BRCA1" in md
        assert "This results in a frameshift variant" not in md
    finally:
        LLMService.set_provider(original_provider)


def test_research_use_disclaimer_enforcement():
    """
    Requirement 2:
    Ensure every generated explanation includes a clear statement that the tool is for research
    prioritization, not clinical diagnosis or treatment, and explicitly state that the prioritization
    score is not a calibrated probability of pathogenicity.
    """
    variant_detail = {
        "variant_id_norm": "17-43093215-TAC-T",
        "chrom": "17",
        "pos": 43093215,
        "ref": "TAC",
        "alt": "T",
        "gene_symbol": "BRCA1",
        "consequence": "frameshift_variant",
        "prioritization_score": 0.8518
    }
    evidence_bundle = {"gene_level_evidence": [], "variant_specific_evidence": [], "literature_evidence": []}
    conflict_report = {"conflict_type": "CONSENSUS_REACHED", "severity": "NONE", "summary": "Consensus", "total_records_analyzed": 1}

    class MockDisclaimerProvider(BaseLLMProvider):
        def get_provider_name(self):
            return "Mock Disclaimer Provider"
        def generate(self, system_prompt, user_prompt, temperature=0.1):
            return (
                "**1. Molecular & Sequence Summary**\n"
                "Summary info.\n"
                "**7. Research-Use Limitations**\n"
                "This analysis is an in silico research decision-support tool and not a clinical diagnosis.\n"
            )

    original_provider = LLMService.get_provider()
    try:
        LLMService.set_provider(MockDisclaimerProvider())
        result = LLMService.generate_explanation(variant_detail, evidence_bundle, conflict_report)
        md = result["explanation_markdown"]

        assert "research prioritization, not clinical diagnosis or treatment" in md
        assert "not a calibrated probability of pathogenicity" in md
    finally:
        LLMService.set_provider(original_provider)


def test_section_6_never_blank():
    """
    Ensure Section 6 is never blank:
    If LLM output has an empty/blank Section 6 or omits it, post-processing
    must reliably populate it with the appropriate single-record or multi-record wording.
    """
    variant_detail = {
        "variant_id_norm": "17-43093215-TAC-T",
        "chrom": "17",
        "pos": 43093215,
        "ref": "TAC",
        "alt": "T",
        "gene_symbol": "BRCA1",
        "consequence": "frameshift_variant",
        "prioritization_score": 0.8518
    }
    evidence_bundle = {"gene_level_evidence": [], "variant_specific_evidence": [{"clinical_significance": "Pathogenic"}], "literature_evidence": []}
    conflict_report = {
        "conflict_type": "CONSENSUS_REACHED",
        "severity": "NONE",
        "summary": "A Pathogenic / Likely Pathogenic consensus is reported in the available aggregated ClinVar record. The available records are insufficient to independently establish whether conflicting variant-level submissions exist.",
        "distinct_categories": ["pathogenic"],
        "total_records_analyzed": 1
    }

    class MockBlankSec6Provider(BaseLLMProvider):
        def get_provider_name(self):
            return "Mock Blank Sec 6 Provider"
        def generate(self, system_prompt, user_prompt, temperature=0.1):
            return (
                "**1. Molecular & Sequence Summary**\n"
                "Summary info.\n"
                "**6. Clinical Discrepancy & Uncertainty Analysis**\n\n"
                "**7. Research-Use Limitations**\n"
                "This analysis is an in silico tool for research prioritization, not clinical diagnosis or treatment. The model prioritization score is an in silico mathematical ranking score and is not a calibrated probability of pathogenicity.\n"
            )

    original_provider = LLMService.get_provider()
    try:
        LLMService.set_provider(MockBlankSec6Provider())
        result = LLMService.generate_explanation(variant_detail, evidence_bundle, conflict_report)
        md = result["explanation_markdown"]

        # Verify Section 6 is populated and not blank
        assert "A Pathogenic / Likely Pathogenic consensus is reported in the available aggregated ClinVar record." in md
        assert "The available records are insufficient to independently establish whether conflicting variant-level submissions exist." in md
    finally:
        LLMService.set_provider(original_provider)



