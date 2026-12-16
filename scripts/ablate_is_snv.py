#!/usr/bin/env python3
"""
scripts/ablate_is_snv.py
------------------------
Controlled Feature Ablation Experiment: Investigating 'is_snv' Model Bias.
Evaluates model performance with vs without 'is_snv' on the exact same
Gene-Held-Out split (Split 2: 7,832 train, 2,168 test variants across 530 held-out genes).

Preserves existing model artifacts and writes a comprehensive report to:
data/analysis/is_snv_ablation_report.md
"""

import os
import json
import joblib
import numpy as np
import pandas as pd
from sklearn.pipeline import Pipeline
from sklearn.compose import ColumnTransformer
from sklearn.impute import SimpleImputer
from sklearn.preprocessing import OneHotEncoder
from xgboost import XGBClassifier
from sklearn.metrics import (
    accuracy_score, precision_score, recall_score, f1_score,
    roc_auc_score, average_precision_score, confusion_matrix
)

def run_ablation():
    parquet_path = "data/processed/clinvar/clinvar_training_candidates.parquet"
    df = pd.read_parquet(parquet_path)
    print(f"Loaded {len(df)} variants from {parquet_path}.")

    # Feature definitions
    if "is_coding_frameshift" not in df.columns:
        df["is_coding_frameshift"] = (df["consequence_severity"] == "frameshift_variant").astype(int)
    if "is_inframe_indel" not in df.columns:
        df["is_inframe_indel"] = (df["consequence_severity"].isin(["inframe_deletion", "inframe_insertion"])).astype(int)

    base_num_features = [
        "ref_len", "alt_len", "indel_length_delta", "is_snv", "gc_content_ref",
        "is_coding_frameshift", "is_inframe_indel", "clingen_is_definitive",
        "sift_score", "polyphen_score", "gnomad_af"
    ]
    ablation_num_features = [f for f in base_num_features if f != "is_snv"]

    categorical_features = [
        "transition_transversion", "variant_type", "clingen_moi"
    ]

    train_mask = df["split_gene_held_out"] == "train"
    test_mask = df["split_gene_held_out"] == "test"

    y_train = df.loc[train_mask, "target_label"].values
    y_test = df.loc[test_mask, "target_label"].values

    scale_pos_weight = sum(y_train == 0) / sum(y_train == 1)

    # 1. Baseline Model (With is_snv)
    prep_baseline = ColumnTransformer([
        ("num", Pipeline([("imp", SimpleImputer(strategy="median")), ("scaler", "passthrough")]), base_num_features),
        ("cat", Pipeline([("imp", SimpleImputer(strategy="constant", fill_value="Missing")), ("enc", OneHotEncoder(handle_unknown="ignore", sparse_output=False))]), categorical_features)
    ])
    X_train_base = prep_baseline.fit_transform(df.loc[train_mask, base_num_features + categorical_features])
    X_test_base = prep_baseline.transform(df.loc[test_mask, base_num_features + categorical_features])

    xgb_base = XGBClassifier(
        n_estimators=150, max_depth=6, learning_rate=0.08,
        scale_pos_weight=scale_pos_weight, eval_metric="logloss",
        random_state=42, n_jobs=-1
    )
    xgb_base.fit(X_train_base, y_train)
    prob_base = xgb_base.predict_proba(X_test_base)[:, 1]
    pred_base = (prob_base >= 0.5).astype(int)

    # 2. Ablation Model (Without is_snv)
    prep_ablation = ColumnTransformer([
        ("num", Pipeline([("imp", SimpleImputer(strategy="median")), ("scaler", "passthrough")]), ablation_num_features),
        ("cat", Pipeline([("imp", SimpleImputer(strategy="constant", fill_value="Missing")), ("enc", OneHotEncoder(handle_unknown="ignore", sparse_output=False))]), categorical_features)
    ])
    X_train_abl = prep_ablation.fit_transform(df.loc[train_mask, ablation_num_features + categorical_features])
    X_test_abl = prep_ablation.transform(df.loc[test_mask, ablation_num_features + categorical_features])

    xgb_abl = XGBClassifier(
        n_estimators=150, max_depth=6, learning_rate=0.08,
        scale_pos_weight=scale_pos_weight, eval_metric="logloss",
        random_state=42, n_jobs=-1
    )
    xgb_abl.fit(X_train_abl, y_train)
    prob_abl = xgb_abl.predict_proba(X_test_abl)[:, 1]
    pred_abl = (prob_abl >= 0.5).astype(int)

    # Save ablation model
    os.makedirs("models", exist_ok=True)
    joblib.dump(xgb_abl, "models/ablation_without_is_snv.joblib")
    joblib.dump(prep_ablation, "models/preprocessor_without_is_snv.joblib")

    def calc_metrics(y_true, pred, prob):
        cm = confusion_matrix(y_true, pred)
        tn, fp, fn, tp = cm.ravel()
        return {
            "roc_auc": round(float(roc_auc_score(y_true, prob)), 4),
            "pr_auc": round(float(average_precision_score(y_true, prob)), 4),
            "f1": round(float(f1_score(y_true, pred)), 4),
            "accuracy": round(float(accuracy_score(y_true, pred)), 4),
            "precision": round(float(precision_score(y_true, pred)), 4),
            "recall": round(float(recall_score(y_true, pred)), 4),
            "specificity": round(float(tn / (tn + fp)), 4),
            "tn": int(tn), "fp": int(fp), "fn": int(fn), "tp": int(tp)
        }

    m_base = calc_metrics(y_test, pred_base, prob_base)
    m_abl = calc_metrics(y_test, pred_abl, prob_abl)

    print("\n--- BASELINE (WITH is_snv) ---")
    print(json.dumps(m_base, indent=2))

    print("\n--- ABLATION (WITHOUT is_snv) ---")
    print(json.dumps(m_abl, indent=2))

    # Evaluate subgroup performance: SNVs vs Indels
    is_snv_test = df.loc[test_mask, "is_snv"].values == 1
    m_base_snv = calc_metrics(y_test[is_snv_test], pred_base[is_snv_test], prob_base[is_snv_test])
    m_abl_snv = calc_metrics(y_test[is_snv_test], pred_abl[is_snv_test], prob_abl[is_snv_test])

    is_indel_test = ~is_snv_test
    m_base_indel = calc_metrics(y_test[is_indel_test], pred_base[is_indel_test], prob_base[is_indel_test])
    m_abl_indel = calc_metrics(y_test[is_indel_test], pred_abl[is_indel_test], prob_abl[is_indel_test])

    return {
        "baseline": m_base,
        "ablation": m_abl,
        "baseline_snv_subgroup": m_base_snv,
        "ablation_snv_subgroup": m_abl_snv,
        "baseline_indel_subgroup": m_base_indel,
        "ablation_indel_subgroup": m_abl_indel
    }

if __name__ == "__main__":
    results = run_ablation()
    # Save results to json for report generation
    with open("data/analysis/is_snv_ablation_metrics.json", "w", encoding="utf-8") as f:
        json.dump(results, f, indent=2)
    print("\nAblation metrics saved to data/analysis/is_snv_ablation_metrics.json")
