"""
scripts/verify_model_reproducibility.py
---------------------------------------
Independent verification: reproduce test metrics from saved model artifacts
and parquet candidates without retraining.
"""

import os
import sys
import pandas as pd
import joblib
from sklearn.metrics import (
    roc_auc_score, average_precision_score, f1_score,
    accuracy_score, precision_score, recall_score, confusion_matrix
)

def verify():
    df = pd.read_parquet("data/processed/clinvar/clinvar_training_candidates.parquet")
    test_mask = df["split_gene_held_out"] == "test"
    
    prep = joblib.load("models/preprocessor_gene_heldout.joblib")
    model = joblib.load("models/xgboost_gene_heldout.joblib")
    
    if "is_coding_frameshift" not in df.columns:
        df["is_coding_frameshift"] = df.get("is_frameshift_candidate", 0).fillna(0).astype(int)
    if "is_inframe_indel" not in df.columns:
        df["is_inframe_indel"] = ((df["variant_type"].isin(["Insertion", "Deletion"])) & (df["indel_length_delta"] % 3 == 0)).astype(int)
        
    feat_cols = [
        "ref_len", "alt_len", "indel_length_delta", "is_snv", "gc_content_ref",
        "is_coding_frameshift", "is_inframe_indel", "clingen_is_definitive",
        "sift_score", "polyphen_score", "gnomad_af",
        "transition_transversion", "variant_type", "clingen_moi"
    ]
    
    X_test = prep.transform(df.loc[test_mask, feat_cols])
    y_test = df.loc[test_mask, "target_label"].values
    
    probs = model.predict_proba(X_test)[:, 1]
    preds = (probs >= 0.5).astype(int)
    
    cm = confusion_matrix(y_test, preds)
    tn, fp, fn, tp = cm.ravel()
    
    reproduced = {
        "roc_auc": round(float(roc_auc_score(y_test, probs)), 4),
        "pr_auc": round(float(average_precision_score(y_test, probs)), 4),
        "f1": round(float(f1_score(y_test, preds)), 4),
        "accuracy": round(float(accuracy_score(y_test, preds)), 4),
        "precision": round(float(precision_score(y_test, preds)), 4),
        "recall": round(float(recall_score(y_test, preds)), 4),
        "specificity": round(float(tn / (tn + fp)), 4),
        "tn": int(tn),
        "fp": int(fp),
        "fn": int(fn),
        "tp": int(tp)
    }
    
    print("--- Independently Reproduced Metrics ---")
    for k, v in reproduced.items():
        print(f"  {k}: {v}")
        
    # Check against saved evaluation_metrics.json
    import json
    with open("data/analysis/evaluation_metrics.json") as f:
        saved = json.load(f)["evaluation_split_2_gene_held_out"]["XGBoost"]
        
    print("\n--- Saved Metrics from evaluation_metrics.json ---")
    for k, v in saved.items():
        print(f"  {k}: {v}")
        
    # Verify exact match
    assert reproduced["roc_auc"] == saved["roc_auc"], f"ROC-AUC mismatch: {reproduced['roc_auc']} vs {saved['roc_auc']}"
    assert reproduced["pr_auc"] == saved["pr_auc"], f"PR-AUC mismatch: {reproduced['pr_auc']} vs {saved['pr_auc']}"
    assert reproduced["f1"] == saved["f1_score"], f"F1 mismatch: {reproduced['f1']} vs {saved['f1_score']}"
    assert reproduced["accuracy"] == saved["accuracy"], f"Accuracy mismatch: {reproduced['accuracy']} vs {saved['accuracy']}"
    assert reproduced["tn"] == saved["confusion_matrix"]["true_negatives"]
    assert reproduced["tp"] == saved["confusion_matrix"]["true_positives"]
    assert reproduced["fn"] == saved["confusion_matrix"]["false_negatives"]
    assert reproduced["fp"] == saved["confusion_matrix"]["false_positives"]
    
    print("\n>>> VERIFICATION SUCCESS: All saved XGBoost metrics reproduced with 100% exact numerical match! <<<")

if __name__ == "__main__":
    verify()
