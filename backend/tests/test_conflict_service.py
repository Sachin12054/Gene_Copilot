"""
backend/tests/test_conflict_service.py
---------------------------------------
Unit and behavioral tests for the ConflictAnalysisService:
- Concordant Pathogenic (No conflict)
- Major discordance (Pathogenic vs Benign -> High severity)
- VUS discordance (Pathogenic vs VUS -> Moderate severity)
- Submissions flagged with conflicting interpretations
- Uncurated variants (Not determined)
"""

import os
import sys
import pytest

# Ensure project root is in sys.path
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..")))

from backend.app.services.conflict_service import ConflictAnalysisService


def test_concordant_assertions():
    evidence = [
        {"clinical_significance": "Pathogenic", "stars": 2, "review_status": "criteria provided, multiple submitters"},
        {"clinical_significance": "Likely pathogenic", "stars": 1, "review_status": "criteria provided, single submitter"}
    ]
    report = ConflictAnalysisService.analyze_variant_conflicts(evidence)
    assert not report["has_conflict"]
    assert report["severity"] == "NONE"
    assert report["conflict_type"] == "CONSENSUS_REACHED"


def test_major_discordance_pathogenic_vs_benign():
    evidence = [
        {"clinical_significance": "Pathogenic", "stars": 1},
        {"clinical_significance": "Benign", "stars": 1}
    ]
    report = ConflictAnalysisService.analyze_variant_conflicts(evidence)
    assert report["has_conflict"]
    assert report["severity"] == "HIGH"
    assert report["conflict_type"] == "MAJOR_DISCORDANCE"
    assert "Critical classification disagreement" in report["summary"]


def test_vus_discordance():
    evidence = [
        {"clinical_significance": "Pathogenic", "stars": 1},
        {"clinical_significance": "Uncertain significance", "stars": 1}
    ]
    report = ConflictAnalysisService.analyze_variant_conflicts(evidence)
    assert report["has_conflict"]
    assert report["severity"] == "MODERATE"
    assert report["conflict_type"] == "VUS_DISCORDANCE"


def test_flagged_conflicting_interpretations_raw():
    evidence = []
    report = ConflictAnalysisService.analyze_variant_conflicts(
        evidence,
        raw_clinical_significance="Conflicting interpretations of pathogenicity",
        review_status="criteria provided, conflicting interpretations"
    )
    assert report["has_conflict"]
    assert report["severity"] == "MODERATE"


def test_uncurated_variant_not_determined():
    evidence = []
    report = ConflictAnalysisService.analyze_variant_conflicts(evidence)
    assert not report["has_conflict"]
    assert report["severity"] == "NONE"
    assert report["conflict_type"] == "NOT_DETERMINED"


def test_missing_or_not_provided_classification_does_not_trigger_false_vus_conflict():
    evidence = [
        {"clinical_significance": "Pathogenic", "stars": 2},
        {"clinical_significance": "Not provided", "stars": 0},
        {"clinical_significance": None, "stars": 0}
    ]
    report = ConflictAnalysisService.analyze_variant_conflicts(evidence)
    # Since the only known clinical category is pathogenic, and others are missing/not provided,
    # it must NOT trigger a false VUS conflict!
    assert not report["has_conflict"]
    assert report["severity"] == "NONE"
    assert "pathogenic" in report["distinct_categories"]


def test_multi_submitter_varying_stars_conflict():
    evidence = [
        {"clinical_significance": "Pathogenic", "stars": 2, "review_status": "criteria provided, multiple submitters"},
        {"clinical_significance": "Likely pathogenic", "stars": 1, "review_status": "criteria provided, single submitter"},
        {"clinical_significance": "Benign", "stars": 1, "review_status": "criteria provided, single submitter"}
    ]
    report = ConflictAnalysisService.analyze_variant_conflicts(evidence)
    assert report["has_conflict"]
    assert report["severity"] == "HIGH"
    assert report["conflict_type"] == "MAJOR_DISCORDANCE"
    assert report["total_records_analyzed"] == 3


def test_single_record_insufficient_for_independent_conflict_evaluation():
    """
    When only a single record is analyzed (<2 records), conflict status cannot be
    independently established, and polished user-facing wording is used.
    """
    evidence = [
        {"clinical_significance": "Pathogenic", "stars": 3, "review_status": "reviewed by expert panel"}
    ]
    report = ConflictAnalysisService.analyze_variant_conflicts(evidence)
    assert not report["has_conflict"]
    assert report["severity"] == "NONE"
    assert report["conflict_type"] == "CONSENSUS_REACHED"
    assert report["total_records_analyzed"] == 1
    assert "A Pathogenic / Likely Pathogenic consensus is reported in the available aggregated ClinVar record." in report["summary"]
    assert "The available records are insufficient to independently establish whether conflicting variant-level submissions exist." in report["summary"]


