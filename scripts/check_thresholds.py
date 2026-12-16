#!/usr/bin/env python3
"""
Inspect threshold effects on OOF predictions across models.
"""
import json
import numpy as np
import pandas as pd
from sklearn.metrics import (
    accuracy_score, precision_score, recall_score, f1_score,
    balanced_accuracy_score, confusion_matrix
)

df = pd.read_parquet("data/processed/clinvar/clinvar_training_candidates.parquet")
train_mask = df["split_gene_held_out"] == "train"
y_train = df.loc[train_mask, "target_label"].values

with open("data/analysis/cv_exploration_results.json") as f:
    cv_res = json.load(f)

for name in ["Baseline_XGBoost_14feat", "XGBoost_EnhancedFeatures_Depth4", "XGBoost_Regularized_Depth3", "HistGradientBoosting_Enhanced"]:
    oof_probs = cv_res[name]["oof_metrics"]
    print(f"\nModel: {name}")
    print(f"Default (t=0.50) OOF Metrics: Acc={oof_probs['accuracy']:.4f}, BalAcc={oof_probs['balanced_accuracy']:.4f}, Sens={oof_probs['recall']:.4f}, Spec={oof_probs['specificity']:.4f}, F1={oof_probs['f1']:.4f}")
