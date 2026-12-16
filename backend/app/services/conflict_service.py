"""
backend/app/services/conflict_service.py
-----------------------------------------
Explicit Evidence Conflict Analysis Service for GeneCopilot AI.

Identifies discordant classifications, conflicting ClinVar submissions,
and classification disagreements across sources without collapsing them
into an unsupported consensus or relying on LLM speculation.
"""

from typing import List, Dict, Any, Optional
import re


class ConflictAnalysisService:
    """
    Analyzes multiple classification assertions for a genomic variant
    and taxonomically categorizes consensus discordance.
    """

    PATHOGENIC_TERMS = {
        "pathogenic", "likely pathogenic", "pathogenic/likely pathogenic",
        "pathogenic, low penetrance", "likely pathogenic, low penetrance"
    }

    BENIGN_TERMS = {
        "benign", "likely benign", "benign/likely benign"
    }

    UNCERTAIN_TERMS = {
        "uncertain significance", "vus", "conflicting interpretations of pathogenicity",
        "uncertain"
    }

    @classmethod
    def normalize_classification(cls, term: Optional[str]) -> str:
        if not term or str(term).lower().strip() in ("none", "nan", ".", "", "not provided", "not_provided"):
            return "missing"
        cleaned = str(term).lower().strip()
        cleaned = re.sub(r"[_\-]+", " ", cleaned)
        if any(p in cleaned for p in cls.PATHOGENIC_TERMS):
            return "pathogenic"
        if any(b in cleaned for b in cls.BENIGN_TERMS):
            return "benign"
        if any(u in cleaned for u in cls.UNCERTAIN_TERMS):
            return "uncertain"
        return "other"

    @classmethod
    def analyze_variant_conflicts(
        cls,
        variant_evidence: List[Dict[str, Any]],
        raw_clinical_significance: Optional[str] = None,
        review_status: Optional[str] = None
    ) -> Dict[str, Any]:
        """
        Analyzes variant-level assertions for internal discordance.
        """
        records_analyzed = []
        classifications_seen = set()
        
        # Check raw clinical significance string (often contains 'Conflicting interpretations')
        raw_sig = (raw_clinical_significance or "").lower()
        has_flagged_conflict = (
            "conflicting" in raw_sig or
            "criteria provided, conflicting interpretations" in (review_status or "").lower()
        )

        for item in variant_evidence:
            sig = item.get("clinical_significance", "")
            norm_class = cls.normalize_classification(sig)
            classifications_seen.add(norm_class)
            records_analyzed.append({
                "source": item.get("source", "ClinVar"),
                "assertion": sig,
                "normalized_category": norm_class,
                "stars": item.get("stars", 0),
                "review_status": item.get("review_status", ""),
                "url": item.get("url", "")
            })

        # Filter out missing/unclassified records when assessing clinical discordance
        clinical_classes = {c for c in classifications_seen if c != "missing"}
        
        has_pathogenic = "pathogenic" in clinical_classes
        has_benign = "benign" in clinical_classes
        has_uncertain = "uncertain" in clinical_classes or has_flagged_conflict

        if has_pathogenic and has_benign:
            severity = "HIGH"
            conflict_type = "MAJOR_DISCORDANCE"
            summary = (
                "Critical classification disagreement: Independent submissions classify this variant "
                "as both Pathogenic/Likely Pathogenic and Benign/Likely Benign."
            )
            recommendation = (
                "High clinical ambiguity. Do not rely on automated consensus. "
                "Requires comprehensive multi-disciplinary team (MDT) and manual ACMG/AMP criteria reassessment."
            )
            has_conflict = True

        elif (has_pathogenic and has_uncertain) or (has_benign and has_uncertain):
            severity = "MODERATE"
            conflict_type = "VUS_DISCORDANCE"
            opposing = "Pathogenic" if has_pathogenic else "Benign"
            summary = (
                f"Moderate discordance: Variant has both {opposing} assertions and Uncertain Significance (VUS) "
                f"or flagged conflicting submissions in ClinVar."
            )
            recommendation = (
                "Conflicting submissions logged. Review submitter criteria, assertion dates, and evidence tiers "
                "to assess whether newer submissions update historical classifications."
            )
            has_conflict = True

        elif has_flagged_conflict:
            severity = "MODERATE"
            conflict_type = "SUBMISSION_DISCORDANCE"
            summary = (
                "ClinVar records explicitly report conflicting interpretations of pathogenicity among submitters."
            )
            recommendation = (
                "Inspect individual submission records on NCBI ClinVar for submitter-specific evidence."
            )
            has_conflict = True

        elif len(clinical_classes) > 1:
            severity = "LOW"
            conflict_type = "MINOR_DISCORDANCE"
            summary = "Minor variation in descriptive assertion terms observed across submissions."
            recommendation = "Review submission details to confirm semantic equivalence."
            has_conflict = True

        elif len(clinical_classes) == 0:
            severity = "NONE"
            conflict_type = "NOT_DETERMINED"
            summary = "Conflict status could not be independently established from the available variant-level records."
            recommendation = "Variant is uncurated or unclassified; clinical consensus cannot be determined."
            has_conflict = False

        elif len(records_analyzed) < 2:
            severity = "NONE"
            conflict_type = "CONSENSUS_REACHED"
            c_label = "Pathogenic / Likely Pathogenic" if "pathogenic" in clinical_classes else (
                "Benign / Likely Benign" if "benign" in clinical_classes else (
                    "Uncertain Significance (VUS)" if "uncertain" in clinical_classes else (', '.join(clinical_classes) or "Reported")
                )
            )
            summary = (
                f"A {c_label} consensus is reported in the available aggregated ClinVar record. "
                "The available records are insufficient to independently establish whether conflicting variant-level submissions exist."
            )
            recommendation = (
                "A single aggregated consensus record is available. Submitter-level conflict status cannot be evaluated without multiple independent submissions."
            )
            has_conflict = False

        else:
            severity = "NONE"
            conflict_type = "CONSENSUS_REACHED"
            summary = f"No classification conflict detected across available records ({', '.join(clinical_classes)})."
            recommendation = "Submissions are concordant according to available criteria."
            has_conflict = False

        return {
            "has_conflict": has_conflict,
            "severity": severity,
            "conflict_type": conflict_type,
            "summary": summary,
            "recommendation": recommendation,
            "distinct_categories": sorted(list(classifications_seen)),
            "total_records_analyzed": len(records_analyzed),
            "records": records_analyzed
        }
