"""
backend/tests/test_clinvar_ingestion_and_correctness.py
-------------------------------------------------------
Regression test suite for ClinVar catalogue ingestion, annotation preservation,
cohort type distinction, and non-overwriting of clinical classifications by ML models.

Tests exact regression cases:
1. Y-630957-CGGCGGA-C (SHOX, inframe_deletion, rs747349135, Uncertain significance, 2 stars)
2. Y-624388-T-TTTG (SHOX, 5_prime_UTR_variant, rs1556450972, Pathogenic assertion preserved)
3. Y-624523-C-A (SHOX, 5_prime_UTR_variant, rs113313554, Benign assertion, 1 star)
4. Y-334466-G-T (PPP2R3B, synonymous_variant, Likely benign assertion, 1 star, no rsID)
5. Cohort type detection (ClinVar catalogue vs patient cohort)
6. Separation of model prioritization scores from clinical classifications
7. Separation of gene-level ClinGen validity from variant-level pathogenicity
8. API endpoints delivering ClinVar metadata
"""

import os
import json
import pytest
from fastapi.testclient import TestClient
from backend.app.main import app
from scripts.vcf_inference_pipeline import (
    validate_vcf_header,
    parse_vcf_records,
    extract_consequence_from_mc,
    extract_clinvar_stars
)
from backend.app.services.rsid_verification_service import RsidVerificationService

CLINVAR_VCF = "data/analyses/run_56b0abac3fbd/clinvar_20261011_papu.vcf"
PATIENT_VCF = "samples/sample_patient_grch38.vcf"
RUN_JSON = "data/analyses/run_56b0abac3fbd/clinvar_20261011_papu_prioritized.json"


def test_cohort_type_detection():
    """Validates that ClinVar catalogue files and patient exome VCFs are correctly distinguished."""
    clinvar_info = validate_vcf_header(CLINVAR_VCF)
    assert clinvar_info["cohort_type"] == "clinvar_catalogue"
    assert clinvar_info["is_clinvar_catalogue"] is True
    assert clinvar_info["effective_assembly"] == "GRCh38"

    patient_info = validate_vcf_header(PATIENT_VCF)
    assert patient_info["cohort_type"] == "patient_cohort"
    assert patient_info["is_clinvar_catalogue"] is False
    assert patient_info["effective_assembly"] == "GRCh38"


def test_consequence_and_star_extractors():
    """Tests the MC consequence parser and ClinVar star calculator."""
    assert extract_consequence_from_mc("SO:0001822|inframe_deletion") == "inframe_deletion"
    assert extract_consequence_from_mc("SO:0001582|initiator_codon_variant,SO:0001583|missense_variant") == "initiator_codon_variant"
    assert extract_consequence_from_mc("SO:0001587|nonsense,SO:0001619|non-coding_transcript_variant") == "stop_gained"
    assert extract_consequence_from_mc(None) is None

    assert extract_clinvar_stars("practice_guideline") == 4
    assert extract_clinvar_stars("reviewed_by_expert_panel") == 3
    assert extract_clinvar_stars("criteria_provided,_multiple_submitters,_no_conflicts") == 2
    assert extract_clinvar_stars("criteria_provided,_single_submitter") == 1
    assert extract_clinvar_stars("no_assertion_criteria_provided") == 0


def test_exact_regression_variant_y_630957():
    """
    Regression Test 1: Exact record Y-630957-CGGCGGA-C.
    Ensures GENEINFO=SHOX:6473 is extracted as SHOX,
    MC=inframe_deletion is extracted as inframe_deletion with is_inframe_indel=1,
    RS=747349135 is confirmed as rs747349135,
    and ClinVar classification (Uncertain significance, 2 stars) is preserved.
    """
    assert os.path.exists(RUN_JSON), f"File {RUN_JSON} not found."
    with open(RUN_JSON, "r", encoding="utf-8") as f:
        data = json.load(f)

    cands = {c["variant_id_norm"]: c for c in data["ranked_candidates"]}
    var = cands.get("Y-630957-CGGCGGA-C")
    assert var is not None, "Variant Y-630957-CGGCGGA-C not found in ranked candidates."

    assert var["gene_symbol"] == "SHOX"
    assert var["consequence"] == "inframe_deletion"
    assert var["is_inframe_indel"] == 1
    assert var["rs_id"] == "rs747349135"
    assert var["source_vcf_id"] == "586581"
    assert var["clinvar_variation_id"] == "586581"
    assert var["clinvar_allele_id"] == "577993"
    assert var["clinvar_clnsig"] == "Uncertain significance"
    assert var["clinvar_review_status"] == "criteria_provided,_multiple_submitters,_no_conflicts"
    assert var["clinvar_stars"] == 2
    assert var["cohort_type"] == "clinvar_catalogue"
    assert var["rs_id_status"] == "confirmed"
    assert round(var["prioritization_score"], 4) == 0.9912


def test_pathogenic_variant_preservation_not_overwritten():
    """
    Regression Test 2: Y-624388-T-TTTG (Pathogenic assertion).
    Ensures that a ClinVar Pathogenic assertion is never overwritten or hidden
    by an in-silico tree model score (e.g. 0.0636, Benign-like).
    """
    with open(RUN_JSON, "r", encoding="utf-8") as f:
        data = json.load(f)

    cands = {c["variant_id_norm"]: c for c in data["ranked_candidates"]}
    var = cands.get("Y-624388-T-TTTG")
    assert var is not None, "Variant Y-624388-T-TTTG not found."

    assert var["gene_symbol"] == "SHOX"
    assert var["consequence"] == "5_prime_UTR_variant"
    assert var["rs_id"] == "rs1556450972"
    assert var["source_vcf_id"] == "191363"
    assert var["clinvar_clnsig"] == "Pathogenic"
    # Clinical ground truth is Pathogenic even though in-silico model scored it low
    assert var["model_classification"] in ("Lower Model Priority", "Lower Priority (Benign-like)")
    assert var["clinvar_clnsig"] != var["model_classification"]


def test_benign_variant_preservation():
    """
    Regression Test 3: Y-624523-C-A (Benign assertion).
    Ensures that ClinVar Benign assertion and 1 star review status are preserved.
    """
    with open(RUN_JSON, "r", encoding="utf-8") as f:
        data = json.load(f)

    cands = {c["variant_id_norm"]: c for c in data["ranked_candidates"]}
    var = cands.get("Y-624523-C-A")
    assert var is not None, "Variant Y-624523-C-A not found."

    assert var["gene_symbol"] == "SHOX"
    assert var["consequence"] == "5_prime_UTR_variant"
    assert var["rs_id"] == "rs113313554"
    assert var["source_vcf_id"] == "191362"
    assert var["clinvar_clnsig"] == "Benign"
    assert var["clinvar_stars"] == 1


def test_likely_benign_variant_preservation():
    """
    Regression Test 4: Y-334466-G-T (Likely benign assertion).
    Ensures PPP2R3B gene symbol, synonymous consequence, and Likely benign status.
    Since dbSNP rsID was not in VCF, preserves source_vcf_id 4681692.
    """
    with open(RUN_JSON, "r", encoding="utf-8") as f:
        data = json.load(f)

    cands = {c["variant_id_norm"]: c for c in data["ranked_candidates"]}
    var = cands.get("Y-334466-G-T")
    assert var is not None, "Variant Y-334466-G-T not found."

    assert var["gene_symbol"] == "PPP2R3B"
    assert var["consequence"] == "synonymous_variant"
    assert var["clinvar_clnsig"] == "Likely benign"
    assert var["clinvar_stars"] == 1
    assert var["source_vcf_id"] == "4681692"


def test_gene_validity_vs_variant_pathogenicity_distinction():
    """
    Validates that ClinGen gene-disease validity is preserved strictly at the gene level
    and never reported as variant-level clinical significance.
    """
    with open(RUN_JSON, "r", encoding="utf-8") as f:
        data = json.load(f)

    for c in data["ranked_candidates"][:50]:
        clingen_status = c.get("clingen_evidence_status")
        clinvar_sig = c.get("clinvar_clnsig")
        # ClinGen status is gene validity (e.g. Definitive, No ClinGen Curation, Strong)
        # ClinVar sig is variant pathogenicity (e.g. Benign, Uncertain significance, Pathogenic)
        assert clingen_status in ("Definitive", "Strong", "Moderate", "Limited", "Disputed", "Refuted", "No ClinGen Curation", "Uncurated")
        if clinvar_sig:
            assert clinvar_sig not in ("Definitive", "Strong", "Moderate", "Limited")


def test_api_endpoints_deliver_clinvar_metadata():
    """
    Verifies that FastAPI backend endpoints deliver cohort_type and ClinVar fields.
    """
    client = TestClient(app)

    # 1. Run summary endpoint
    res_run = client.get("/api/analyses/run_56b0abac3fbd")
    assert res_run.status_code == 200
    run_data = res_run.json()
    assert run_data["cohort_type"] == "clinvar_catalogue"

    # 2. Variants list endpoint
    res_vars = client.get("/api/analyses/run_56b0abac3fbd/variants?page=1&page_size=20")
    assert res_vars.status_code == 200
    vars_data = res_vars.json()
    assert vars_data["total_variants"] == 2399
    
    first_var = vars_data["variants"][0]
    assert first_var["cohort_type"] == "clinvar_catalogue"
    assert first_var["clinvar_clnsig"] is not None

    # 3. Variant detail endpoint for Y-630957-CGGCGGA-C
    res_detail = client.get("/api/analyses/run_56b0abac3fbd/variants/Y-630957-CGGCGGA-C")
    assert res_detail.status_code == 200
    detail = res_detail.json()
    assert detail["variant_id_norm"] == "Y-630957-CGGCGGA-C"
    assert detail["gene_symbol"] == "SHOX"
    assert detail["consequence"] == "inframe_deletion"
    assert detail["rs_id"] == "rs747349135"
    assert detail["clinvar_clnsig"] == "Uncertain significance"
    assert detail["clinvar_stars"] == 2
    assert detail["cohort_type"] == "clinvar_catalogue"
    assert detail["raw_features"]["is_inframe_indel"] == 1
    assert detail["raw_features"]["is_coding_frameshift"] == 0
    # Inframe deletion: SIFT and PolyPhen must be Not applicable
    assert detail["raw_feature_details"]["sift_score"]["status"] == "not_applicable"
    assert detail["raw_feature_details"]["polyphen_score"]["status"] == "not_applicable"
