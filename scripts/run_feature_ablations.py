#!/usr/bin/env python3
"""
scripts/run_feature_ablations.py
--------------------------------
Executes 5 controlled feature ablation experiments on the primary Gene-Held-Out
evaluation split (Split 2, Train N=7,832, Test N=2,168, Zero Gene Overlap):
1. Sequence-derived features only (ref_len, alt_len, indel_length_delta, is_snv, gc_content_ref, transition_transversion, variant_type)
2. Sequence-derived features + ClinGen gene-disease validity (clingen_is_definitive, clingen_moi)
3. Sequence-derived features + VEP in silico scores (sift_score, polyphen_score)
4. Sequence-derived features + gnomAD population frequencies (gnomad_af)
5. Reliable Offline Inference-Time Model (Sequence + ClinGen) vs Full 14-feature model

Computes: ROC-AUC, PR-AUC, Precision, Recall/Sensitivity, Specificity, F1, Confusion Matrix, Brier score.
"""

import os
import json
import joblib
import numpy as np
import pandas as pd
from sklearn.pipeline import Pipeline
from sklearn.compose import ColumnTransformer
from sklearn.impute import SimpleImputer
from sklearn.preprocessing import StandardScaler, OneHotEncoder
from xgboost import XGBClassifier
from sklearn.metrics import (
    accuracy_score, precision_score, recall_score, f1_score,
    roc_auc_score, average_precision_score, confusion_matrix,
    brier_score_loss
)

parquet_path = "data/processed/clinvar/clinvar_training_candidates.parquet"
df = pd.read_parquet(parquet_path)

# Biological flags
df["is_coding_frameshift"] = (df["consequence_severity"] == "frameshift_variant").astype(int)
df["is_inframe_indel"] = (df["consequence_severity"].isin(["inframe_deletion", "inframe_insertion"])).astype(int)

train_mask = df["split_gene_held_out"] == "train"
test_mask = df["split_gene_held_out"] == "test"

y_train = df.loc[train_mask, "target_label"].values
y_test = df.loc[test_mask, "target_label"].values

scale_pos_weight = sum(y_train == 0) / sum(y_train == 1)

# Define feature sets
ablation_configs = {
    "Ablation_1_Sequence_Only": {
        "num": ["ref_len", "alt_len", "indel_length_delta", "is_snv", "gc_content_ref"],
        "cat": ["transition_transversion", "variant_type"],
        "desc": "Sequence-derived features only (100% available directly from VCF)"
    },
    "Ablation_2_Sequence_Plus_ClinGen": {
        "num": ["ref_len", "alt_len", "indel_length_delta", "is_snv", "gc_content_ref", "clingen_is_definitive"],
        "cat": ["transition_transversion", "variant_type", "clingen_moi"],
        "desc": "Sequence-derived features + ClinGen gene validity"
    },
    "Ablation_3_Sequence_Plus_VEP_InSilico": {
        "num": ["ref_len", "alt_len", "indel_length_delta", "is_snv", "gc_content_ref", "sift_score", "polyphen_score"],
        "cat": ["transition_transversion", "variant_type"],
        "desc": "Sequence-derived features + VEP in silico predictions (SIFT, PolyPhen)"
    },
    "Ablation_4_Sequence_Plus_gnomAD": {
        "num": ["ref_len", "alt_len", "indel_length_delta", "is_snv", "gc_content_ref", "gnomad_af"],
        "cat": ["transition_transversion", "variant_type"],
        "desc": "Sequence-derived features + gnomAD population allele frequencies"
    },
    "Ablation_5_Full_Baseline_Model": {
        "num": [
            "ref_len", "alt_len", "indel_length_delta", "is_snv", "gc_content_ref",
            "is_coding_frameshift", "is_inframe_indel", "clingen_is_definitive",
            "sift_score", "polyphen_score", "gnomad_af"
        ],
        "cat": ["transition_transversion", "variant_type", "clingen_moi"],
        "desc": "Full 14-feature baseline model (Sequence + ClinGen + VEP + gnomAD)"
    }
}

def evaluate_model(num_cols, cat_cols, name):
    num_pipe = Pipeline([
        ("imputer", SimpleImputer(strategy="median")),
        ("scaler", "passthrough")
    ])
    cat_pipe = Pipeline([
        ("imputer", SimpleImputer(strategy="constant", fill_value="Missing")),
        ("encoder", OneHotEncoder(handle_unknown="ignore", sparse_output=False))
    ])
    
    prep = ColumnTransformer([
        ("num", num_pipe, num_cols),
        ("cat", cat_pipe, cat_cols)
    ])
    
    X_train_raw = df.loc[train_mask, num_cols + cat_cols]
    X_test_raw = df.loc[test_mask, num_cols + cat_cols]
    
    X_train_trans = prep.fit_transform(X_train_raw)
    X_test_trans = prep.transform(X_test_raw)
    
    model = XGBClassifier(
        n_estimators=150, max_depth=6, learning_rate=0.08,
        scale_pos_weight=scale_pos_weight, eval_metric="logloss",
        random_state=42, n_jobs=-1
    )
    model.fit(X_train_trans, y_train)
    
    y_pred = model.predict(X_test_trans)
    y_prob = model.predict_proba(X_test_trans)[:, 1]
    
    cm = confusion_matrix(y_test, y_pred)
    tn, fp, fn, tp = cm.ravel()
    
    metrics = {
        "name": name,
        "feature_count_raw": len(num_cols) + len(cat_cols),
        "feature_count_transformed": X_train_trans.shape[1],
        "accuracy": round(float(accuracy_score(y_test, y_pred)), 4),
        "precision": round(float(precision_score(y_test, y_pred, zero_division=0)), 4),
        "recall_sensitivity": round(float(recall_score(y_test, y_pred, zero_division=0)), 4),
        "specificity": round(float(tn / (tn + fp)), 4),
        "f1_score": round(float(f1_score(y_test, y_pred, zero_division=0)), 4),
        "roc_auc": round(float(roc_auc_score(y_test, y_prob)), 4),
        "pr_auc": round(float(average_precision_score(y_test, y_prob)), 4),
        "brier_score": round(float(brier_score_loss(y_test, y_prob)), 4),
        "confusion_matrix": {"tn": int(tn), "fp": int(fp), "fn": int(fn), "tp": int(tp)}
    }
    return metrics, model, prep

results = {}
print("="*70)
print("RUNNING 5 CONTROLLED FEATURE ABLATIONS ON SPLIT 2 (GENE-HELD-OUT)")
print(f"Train size: {len(y_train)}, Test size: {len(y_test)} (Zero Gene Overlap)")
print("="*70)

for ab_key, cfg in ablation_configs.items():
    print(f"\nEvaluating: {ab_key} ({cfg['desc']})...")
    metrics, _, _ = evaluate_model(cfg["num"], cfg["cat"], ab_key)
    results[ab_key] = metrics
    print(f"  ROC-AUC: {metrics['roc_auc']:.4f} | PR-AUC: {metrics['pr_auc']:.4f} | F1: {metrics['f1_score']:.4f} | Recall: {metrics['recall_sensitivity']:.4f} | Spec: {metrics['specificity']:.4f}")

out_json = "data/analysis/feature_ablation_results.json"
with open(out_json, "w", encoding="utf-8") as f:
    json.dump(results, f, indent=2)

print(f"\nSaved ablation results to {out_json}")
