"""
backend/tests/test_rsid_verification.py
---------------------------------------
Acceptance test suite for allele-specific rsID verification.

Requirements Tested:
1. Multiallelic G>A,C record where only one alternate allele matches the supplied rsID.
2. An allele with no authoritative identifier match (novel or unassigned).
3. A confirmed exact allele match (coordinates, assembly, REF, ALT).
4. External lookup timeout or unavailable service (fails safely without crashing).
5. GRCh38 coordinate and REF/ALT mismatch (detected and labeled mismatch).
6. Non-inference of pathogenicity from rsID presence/absence.
7. Preservation of source_vcf_id metadata.
"""

import pytest
import urllib.error
from unittest.mock import patch
from backend.app.services.rsid_verification_service import (
    RsidVerificationService,
    RsidVerificationResult
)


def test_multiallelic_g_a_c_only_one_allele_matches():
    """
    Test 1: Multiallelic G>A,C record at chr12:123621783 with rs200304161.
    dbSNP rs200304161 strictly defines the G>A transition allele.
    After decomposition:
    - 12-123621783-G-A must be confirmed.
    - 12-123621783-G-C must NOT be confirmed; source_vcf_id must be preserved as unverified.
    """
    chrom = "12"
    pos = 123621783
    ref = "G"
    vcf_id = "rs200304161"

    # Biallelic allele 1: G>A
    res_a = RsidVerificationService.verify_variant(chrom, pos, ref, "A", vcf_id)
    assert res_a.status == "confirmed"
    assert res_a.confirmed_rs_id == "rs200304161"
    assert res_a.source_vcf_id == "rs200304161"
    assert "Confirmed exact allele match" in res_a.details

    # Biallelic allele 2: G>C
    res_c = RsidVerificationService.verify_variant(chrom, pos, ref, "C", vcf_id)
    assert res_c.status == "unverified"
    assert res_c.confirmed_rs_id is None
    assert res_c.source_vcf_id == "rs200304161"
    assert "Allele mismatch" in res_c.details

    # Batch verification check
    records = [
        {"chrom": "12", "pos": 123621783, "ref": "G", "alt": "A", "id": "rs200304161"},
        {"chrom": "12", "pos": 123621783, "ref": "G", "alt": "C", "id": "rs200304161"},
    ]
    verified = RsidVerificationService.verify_biallelic_records(records, assembly="GRCh38")
    assert verified[0]["rs_id"] == "rs200304161"
    assert verified[0]["rs_id_status"] == "confirmed"
    assert verified[0]["source_vcf_id"] == "rs200304161"

    assert verified[1]["rs_id"] is None
    assert verified[1]["rs_id_status"] == "unverified"
    assert verified[1]["source_vcf_id"] == "rs200304161"


def test_allele_with_no_authoritative_identifier_match():
    """
    Test 2: An allele with no identifier match (novel variant or uncataloged identifier).
    Must return status='novel' for missing ID, and status='unverified' for unknown rsID.
    """
    # 2a: Missing / dot in VCF
    res_none = RsidVerificationService.verify_variant("1", 155205500, "A", "G", None)
    assert res_none.status == "novel"
    assert res_none.confirmed_rs_id is None
    assert res_none.source_vcf_id is None

    res_dot = RsidVerificationService.verify_variant("9", 1000000, "C", "T", ".")
    assert res_dot.status == "novel"
    assert res_dot.confirmed_rs_id is None
    assert res_dot.source_vcf_id is None

    # 2b: Unknown rsID that returns 404 from external database
    with patch.object(RsidVerificationService, "_query_ensembl_variation", side_effect=urllib.error.HTTPError(
        url="http://mock", code=404, msg="Not Found", hdrs={}, fp=None
    )):
        res_unknown = RsidVerificationService.verify_variant("1", 1000, "A", "G", "rs99999999999")
        assert res_unknown.status == "unverified"
        assert res_unknown.confirmed_rs_id is None
        assert res_unknown.source_vcf_id == "rs99999999999"


def test_confirmed_exact_allele_match():
    """
    Test 3: Confirmed exact allele matches across SNVs and Indels.
    Validates assembly, chromosome, position, REF, and ALT.
    """
    # Indel: BRCA1 2 bp deletion rs886040024
    res_brca1 = RsidVerificationService.verify_variant("17", 43093215, "TAC", "T", "rs886040024")
    assert res_brca1.status == "confirmed"
    assert res_brca1.confirmed_rs_id == "rs886040024"
    assert res_brca1.source_vcf_id == "rs886040024"

    # SNV: GNAS rs2146291027 G>T
    res_gnas = RsidVerificationService.verify_variant("20", 58909994, "G", "T", "rs2146291027")
    assert res_gnas.status == "confirmed"
    assert res_gnas.confirmed_rs_id == "rs2146291027"

    # SNV: PRCD rs527451635 C>T
    res_prcd = RsidVerificationService.verify_variant("17", 76540193, "C", "T", "rs527451635")
    assert res_prcd.status == "confirmed"
    assert res_prcd.confirmed_rs_id == "rs527451635"


def test_external_lookup_timeout_and_unavailable_service():
    """
    Test 4: External lookup timeout or unavailable service.
    Must fail safely by preserving the original ID as source metadata
    and labeling the identifier as 'unverified' without raising an exception.
    """
    # 4a: Timeout
    with patch.object(RsidVerificationService, "_query_ensembl_variation", side_effect=TimeoutError("Request timed out")):
        res_timeout = RsidVerificationService.verify_variant(
            "5", 123456, "A", "G", "rs777888999", enable_external=True
        )
        assert res_timeout.status == "unverified"
        assert res_timeout.confirmed_rs_id is None
        assert res_timeout.source_vcf_id == "rs777888999"
        assert "timed out" in res_timeout.details or "unreachable" in res_timeout.details

    # 4b: Service unavailable (HTTP 503)
    with patch.object(RsidVerificationService, "_query_ensembl_variation", side_effect=urllib.error.HTTPError(
        url="http://mock", code=503, msg="Service Unavailable", hdrs={}, fp=None
    )):
        res_503 = RsidVerificationService.verify_variant(
            "5", 123456, "A", "G", "rs777888999", enable_external=True
        )
        assert res_503.status == "unverified"
        assert res_503.confirmed_rs_id is None
        assert res_503.source_vcf_id == "rs777888999"

    # 4c: Network failure (URLError)
    with patch.object(RsidVerificationService, "_query_ensembl_variation", side_effect=urllib.error.URLError("Connection refused")):
        res_conn = RsidVerificationService.verify_variant(
            "5", 123456, "A", "G", "rs777888999", enable_external=True
        )
        assert res_conn.status == "unverified"
        assert res_conn.confirmed_rs_id is None
        assert res_conn.source_vcf_id == "rs777888999"


def test_grch38_coordinate_and_ref_alt_mismatch():
    """
    Test 5: GRCh38 coordinate and REF/ALT mismatch detection.
    When an rsID maps to locus A on GRCh38, but the input VCF specifies locus B,
    or specifies a conflicting REF allele, it must return status='mismatch'.
    """
    # Coordinate mismatch: rs200304161 is at chr12:123621783, input says 99999999
    res_pos_mismatch = RsidVerificationService.verify_variant("12", 99999999, "G", "A", "rs200304161")
    assert res_pos_mismatch.status == "mismatch"
    assert res_pos_mismatch.confirmed_rs_id is None
    assert res_pos_mismatch.source_vcf_id == "rs200304161"
    assert "Genomic coordinate mismatch" in res_pos_mismatch.details

    # Chromosome mismatch: rs200304161 is on chr12, input says chr13
    res_chr_mismatch = RsidVerificationService.verify_variant("13", 123621783, "G", "A", "rs200304161")
    assert res_chr_mismatch.status == "mismatch"
    assert res_chr_mismatch.confirmed_rs_id is None
    assert "coordinate mismatch" in res_chr_mismatch.details

    # REF allele mismatch: rs200304161 has REF G, input specifies REF T
    res_ref_mismatch = RsidVerificationService.verify_variant("12", 123621783, "T", "A", "rs200304161")
    assert res_ref_mismatch.status == "mismatch"
    assert res_ref_mismatch.confirmed_rs_id is None
    assert "Reference allele mismatch" in res_ref_mismatch.details

    # Assembly mismatch
    res_asm_mismatch = RsidVerificationService.verify_variant("12", 123621783, "G", "A", "rs200304161", assembly="GRCh37")
    assert res_asm_mismatch.status == "mismatch"
    assert res_asm_mismatch.confirmed_rs_id is None
    assert "Assembly mismatch" in res_asm_mismatch.details


def test_no_pathogenicity_inference_from_rsid():
    """
    Test 6: Scientific integrity verification.
    rsID verification status ('confirmed', 'unverified', 'novel', 'mismatch')
    describes variant identifier provenance only; it MUST NOT change the model's
    underlying prioritization score or alter clinical classification.
    """
    res_confirmed = RsidVerificationService.verify_variant("12", 123621783, "G", "A", "rs200304161")
    res_unverified = RsidVerificationService.verify_variant("12", 123621783, "G", "C", "rs200304161")
    res_novel = RsidVerificationService.verify_variant("1", 155205500, "A", "G", None)

    # Resulting objects have no clinical classification fields
    assert not hasattr(res_confirmed, "clinical_significance")
    assert not hasattr(res_unverified, "clinical_significance")
    assert not hasattr(res_novel, "clinical_significance")
    assert not hasattr(res_confirmed, "prioritization_score")
