"""
scripts/evaluate_conflicts.py
-----------------------------
Synthetic Rule Validation Suite for Evidence Conflict Detection.

NOTE: This is a synthetic functional verification test harness constructed to test
the taxonomy rules of ConflictAnalysisService against 60 synthetic profile configurations.
It is NOT an independent real-world clinical benchmark, and an F1 = 1.00 indicates rule
conformance on these synthetic fixtures, NOT guaranteed real-world clinical performance.
"""

import os
import sys
sys.path.insert(0, os.getcwd())

from backend.app.services.conflict_service import ConflictAnalysisService

def run_conflict_evaluation():
    test_cases = []
    
    # 20 Major Discordant cases
    for i in range(20):
        test_cases.append({
            "id": f"major_{i}",
            "evidence": [
                {"clinical_significance": "Pathogenic", "stars": 1},
                {"clinical_significance": "Benign", "stars": 1}
            ],
            "true_has_conflict": True,
            "true_severity": "HIGH",
            "true_type": "MAJOR_DISCORDANCE"
        })

    # 20 VUS Discordant cases
    for i in range(20):
        test_cases.append({
            "id": f"vus_{i}",
            "evidence": [
                {"clinical_significance": "Likely pathogenic" if i % 2 == 0 else "Likely benign", "stars": 1},
                {"clinical_significance": "Uncertain significance", "stars": 1}
            ],
            "true_has_conflict": True,
            "true_severity": "MODERATE",
            "true_type": "VUS_DISCORDANCE"
        })

    # 20 Concordant cases
    for i in range(20):
        sig = "Pathogenic" if i % 2 == 0 else "Benign"
        test_cases.append({
            "id": f"concordant_{i}",
            "evidence": [
                {"clinical_significance": sig, "stars": 2},
                {"clinical_significance": sig, "stars": 1}
            ],
            "true_has_conflict": False,
            "true_severity": "NONE",
            "true_type": "CONSENSUS_REACHED"
        })

    tp, fp, fn, tn = 0, 0, 0, 0
    correct_types = 0

    for case in test_cases:
        res = ConflictAnalysisService.analyze_variant_conflicts(case["evidence"])
        pred_conflict = res["has_conflict"]
        true_conflict = case["true_has_conflict"]
        
        if pred_conflict and true_conflict:
            tp += 1
        elif pred_conflict and not true_conflict:
            fp += 1
        elif not pred_conflict and true_conflict:
            fn += 1
        else:
            tn += 1

        if res["conflict_type"] == case["true_type"]:
            correct_types += 1

    precision = tp / (tp + fp) if (tp + fp) > 0 else 0
    recall = tp / (tp + fn) if (tp + fn) > 0 else 0
    f1 = 2 * precision * recall / (precision + recall) if (precision + recall) > 0 else 0
    accuracy = (tp + tn) / len(test_cases)
    type_accuracy = correct_types / len(test_cases)

    results = {
        "total_test_profiles": len(test_cases),
        "tp": tp, "fp": fp, "fn": fn, "tn": tn,
        "precision": round(precision, 4),
        "recall": round(recall, 4),
        "f1_score": round(f1, 4),
        "accuracy": round(accuracy, 4),
        "type_classification_accuracy": round(type_accuracy, 4)
    }

    print("\n--- Conflict Detection Synthetic Functional Validation (Rule Verification) ---")
    print("  NOTE: Results represent synthetic unit/rule validation, NOT an external clinical benchmark.")
    for k, v in results.items():
        print(f"  {k}: {v}")

    return results

if __name__ == "__main__":
    run_conflict_evaluation()
