"""
backend/tests/test_genomic_annotations.py
-----------------------------------------
Test suite for genomic annotation handling, source attribution, allele confirmation,
and explicit 5-state biological applicability tracking:
1. "available"
2. "not_applicable"
3. "not_found"
4. "lookup_failed"
5. "not_retrieved"

Guarantees:
- Never imputes zero or fabricates values (true nulls preserved).
- Confirms genome assembly (GRCh38) and allele mapping before associating annotations.
- Prevents mismatched alleles from inheriting annotations from sibling alleles.
"""

import math
import glob
import os
import pytest
from fastapi.testclient import TestClient

from backend.app.main import app
from backend.app.services.annotation_service import AnnotationService
from backend.app.schemas import VariantDetail, FeatureAnnotationDetail

client = TestClient(app)

def test_available_missense_annotations_with_source():
    """
    Missense variants (e.g. GNAS 20-58909994-G-T) with precomputed VEP predictions
    must return status 'available', exact numerical values, and authoritative sources.
    """
    raw_feats = {
        "ref_len": 1,
        "alt_len": 1,
        "indel_length_delta": 0,
        "is_snv": 1,
        "gc_content_ref": 1.0,
        "transition_transversion": "TRANSVERSION",
        "variant_type": "single nucleotide variant",
        "is_coding_frameshift": 0,
        "is_inframe_indel": 0,
        "clingen_is_definitive": 1,
        "clingen_moi": "AD",
        "sift_score": 0.0,
        "polyphen_score": 0.982,
        "gnomad_af": None
    }
    
    details = AnnotationService.evaluate_feature_annotations(
        chrom="20",
        pos=58909994,
        ref="G",
        alt="T",
        consequence="missense_variant",
        annotation_status="cached",
        rs_id_status="confirmed",
        raw_features=raw_feats,
        gene_symbol="GNAS",
        clingen_evidence_status="Definitive"
    )
    
    # SIFT
    sift = details["sift_score"]
    assert sift["status"] == "available"
    assert sift["value"] == 0.0
    assert sift["source"] == "Ensembl VEP (GRCh38)"
    assert sift["source_assembly"] == "GRCh38"
    assert sift["allele_confirmed"] is True
    assert sift["is_missing"] is False

    # PolyPhen-2
    poly = details["polyphen_score"]
    assert poly["status"] == "available"
    assert poly["value"] == 0.982
    assert poly["source"] == "Ensembl VEP (GRCh38)"
    assert poly["allele_confirmed"] is True
    assert poly["is_missing"] is False

    # gnomAD AF (unobserved in cohort)
    gnomad = details["gnomad_af"]
    assert gnomad["status"] == "not_found"
    assert gnomad["value"] is None
    assert gnomad["source"] == "gnomAD v3.1.2 (via Ensembl VEP)"
    assert gnomad["is_missing"] is True


def test_not_applicable_for_non_missense_frameshift():
    """
    For frameshift deletions (e.g. BRCA1 17-43093215-TAC-T), SIFT and PolyPhen-2
    evaluate only single amino acid substitutions and must be labeled 'not_applicable'.
    True nulls must be preserved without zero-imputation.
    """
    raw_feats = {
        "ref_len": 3,
        "alt_len": 1,
        "indel_length_delta": -2,
        "is_snv": 0,
        "gc_content_ref": 0.3333,
        "transition_transversion": "NON_SNV",
        "variant_type": "Deletion",
        "is_coding_frameshift": 1,
        "is_inframe_indel": 0,
        "clingen_is_definitive": 1,
        "clingen_moi": "AD",
        "sift_score": None,
        "polyphen_score": None,
        "gnomad_af": None
    }
    
    details = AnnotationService.evaluate_feature_annotations(
        chrom="17",
        pos=43093215,
        ref="TAC",
        alt="T",
        consequence="frameshift_variant",
        annotation_status="cached",
        rs_id_status="confirmed",
        raw_features=raw_feats,
        gene_symbol="BRCA1",
        clingen_evidence_status="Definitive"
    )
    
    # SIFT
    sift = details["sift_score"]
    assert sift["status"] == "not_applicable"
    assert sift["status_label"] == "Not applicable (Non-missense)"
    assert sift["value"] is None
    assert "evaluates single amino acid substitutions" in sift["reason"]
    assert "frameshift variant" in sift["reason"]
    assert sift["is_missing"] is True

    # PolyPhen-2
    poly = details["polyphen_score"]
    assert poly["status"] == "not_applicable"
    assert poly["status_label"] == "Not applicable (Non-missense)"
    assert poly["value"] is None
    assert "evaluates single amino acid substitutions" in poly["reason"]
    assert poly["is_missing"] is True

    # gnomAD AF
    gnomad = details["gnomad_af"]
    assert gnomad["status"] == "not_found"
    assert gnomad["value"] is None
    assert gnomad["is_missing"] is True
    assert "not observed in gnomAD" in gnomad["reason"]


def test_not_applicable_for_synonymous_and_stop_gained():
    """
    Synonymous and stop_gained variants must have SIFT and PolyPhen marked as 'not_applicable'.
    Available gnomAD frequency must be marked 'available' with exact frequency.
    """
    raw_feats = {
        "sift_score": None,
        "polyphen_score": None,
        "gnomad_af": 7.638e-06
    }
    
    details = AnnotationService.evaluate_feature_annotations(
        chrom="17",
        pos=76540193,
        ref="C",
        alt="T",
        consequence="stop_gained",
        annotation_status="cached",
        rs_id_status="confirmed",
        raw_features=raw_feats,
        gene_symbol="PRCD"
    )
    
    assert details["sift_score"]["status"] == "not_applicable"
    assert details["sift_score"]["value"] is None
    assert details["polyphen_score"]["status"] == "not_applicable"
    assert details["polyphen_score"]["value"] is None
    
    assert details["gnomad_af"]["status"] == "available"
    assert details["gnomad_af"]["value"] == 7.638e-06
    assert details["gnomad_af"]["source"] == "gnomAD v3.1.2 (via Ensembl VEP)"


def test_lookup_failed_handling():
    """
    When the annotation service fails or times out (annotation_status='api_failed'),
    external annotations must be categorized as 'lookup_failed' with preserved nulls.
    """
    raw_feats = {
        "sift_score": None,
        "polyphen_score": None,
        "gnomad_af": None
    }
    
    details = AnnotationService.evaluate_feature_annotations(
        chrom="7",
        pos=117559590,
        ref="ATCT",
        alt="A",
        consequence="inframe_deletion",
        annotation_status="api_failed",
        rs_id_status="unverified",
        raw_features=raw_feats,
        gene_symbol="CFTR"
    )
    
    assert details["gnomad_af"]["status"] == "lookup_failed"
    assert details["gnomad_af"]["status_label"] == "Lookup failed"
    assert details["gnomad_af"]["value"] is None
    assert details["gnomad_af"]["is_missing"] is True


def test_not_retrieved_handling():
    """
    When an annotation lookup was not attempted (novel variant or unannotated status),
    external annotations must be labeled 'not_retrieved'.
    """
    raw_feats = {
        "sift_score": None,
        "polyphen_score": None,
        "gnomad_af": None
    }
    
    details = AnnotationService.evaluate_feature_annotations(
        chrom="9",
        pos=1000000,
        ref="C",
        alt="T",
        consequence="unknown",
        annotation_status="unannotated",
        rs_id_status="novel",
        raw_features=raw_feats,
        gene_symbol="NOVEL_GENE"
    )
    
    assert details["sift_score"]["status"] == "not_retrieved"
    assert details["polyphen_score"]["status"] == "not_retrieved"
    assert details["gnomad_af"]["status"] == "not_retrieved"
    assert details["gnomad_af"]["value"] is None


def test_incorrect_allele_match_prevention():
    """
    Allele mismatch guard:
    When rs_id_status='mismatch' (e.g. 12-123621783-G-C where rs200304161 belongs to G>A),
    the annotation from the mismatched record must NOT be associated with this allele.
    """
    raw_feats = {
        "sift_score": None,
        "polyphen_score": None,
        "gnomad_af": 0.0001396  # Inherited from mismatched G>A record
    }
    
    details = AnnotationService.evaluate_feature_annotations(
        chrom="12",
        pos=123621783,
        ref="G",
        alt="C",
        consequence="synonymous_variant",
        annotation_status="cached",
        rs_id_status="mismatch",
        raw_features=raw_feats,
        gene_symbol="EIF2B1"
    )
    
    # Must flag allele mismatch and refuse association
    gnomad = details["gnomad_af"]
    assert gnomad["status"] == "not_found"
    assert gnomad["status_label"] == "Not found (Allele mismatch)"
    assert gnomad["value"] is None
    assert gnomad["allele_confirmed"] is False
    assert "allele mismatch" in gnomad["reason"].lower()


def test_strict_null_preservation_no_zero_imputation():
    """
    Verify that None, float('nan'), and np.nan are never turned into 0.0 or fabricated numbers.
    """
    raw_feats = {
        "sift_score": float("nan"),
        "polyphen_score": None,
        "gnomad_af": float("nan")
    }
    
    details = AnnotationService.evaluate_feature_annotations(
        chrom="17",
        pos=43093215,
        ref="TAC",
        alt="T",
        consequence="frameshift_variant",
        annotation_status="cached",
        rs_id_status="confirmed",
        raw_features=raw_feats,
        gene_symbol="BRCA1"
    )
    
    for k in ["sift_score", "polyphen_score", "gnomad_af"]:
        assert details[k]["value"] is None
        assert details[k]["is_missing"] is True
        assert details[k]["value"] != 0.0


def test_api_endpoint_delivers_feature_details_for_brca1():
    """
    End-to-end verification via FastAPI test client:
    Query the latest analysis run for 17-43093215-TAC-T.
    Verify that raw_feature_details is populated, true nulls are preserved,
    SIFT/PolyPhen are 'not_applicable', and gnomAD is 'not_found'.
    """
    # Find latest run
    run_matches = glob.glob(os.path.join("data", "analyses", "run_*", "*_prioritized.json"))
    assert len(run_matches) > 0, "At least one analysis run must exist"
    
    latest_json = sorted(run_matches, key=os.path.getmtime)[-1]
    run_id = os.path.basename(os.path.dirname(latest_json))
    
    response = client.get(f"/api/analyses/{run_id}/variants/17-43093215-TAC-T")
    assert response.status_code == 200, f"Failed with {response.text}"
    
    data = response.json()
    assert data["variant_id_norm"] == "17-43093215-TAC-T"
    assert data["consequence"] == "frameshift_variant"
    
    # Check raw_features null preservation
    raw_features = data["raw_features"]
    assert raw_features["sift_score"] is None
    assert raw_features["polyphen_score"] is None
    assert raw_features["gnomad_af"] is None

    # Check raw_feature_details
    assert "raw_feature_details" in data
    rfd = data["raw_feature_details"]
    
    # SIFT
    assert rfd["sift_score"]["status"] == "not_applicable"
    assert rfd["sift_score"]["value"] is None
    assert rfd["sift_score"]["source"] == "Ensembl VEP (GRCh38)"
    assert "single amino acid substitutions" in rfd["sift_score"]["reason"]
    
    # PolyPhen-2
    assert rfd["polyphen_score"]["status"] == "not_applicable"
    assert rfd["polyphen_score"]["value"] is None
    assert rfd["polyphen_score"]["source"] == "Ensembl VEP (GRCh38)"
    
    # gnomAD AF
    assert rfd["gnomad_af"]["status"] == "not_found"
    assert rfd["gnomad_af"]["value"] is None
    assert rfd["gnomad_af"]["source"] == "gnomAD v3.1.2 (via Ensembl VEP)"
    
    # Sequence feature
    assert rfd["is_snv"]["status"] == "available"
    assert rfd["is_snv"]["value"] == 0
    assert rfd["is_snv"]["source"] == "Derived from genomic sequence"
