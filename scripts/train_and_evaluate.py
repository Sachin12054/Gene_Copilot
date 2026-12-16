#!/usr/bin/env python3
"""
GeneCopilot AI - Baseline Model Training, Evaluation & SHAP Explanation
-----------------------------------------------------------------------
Trains Logistic Regression, Random Forest, and XGBoost on leakage-safe partitions:
1. Split 2: Gene-Held-Out Evaluation (PRIMARY generalization benchmark)
2. Split 1: Variant-Disjoint Evaluation (SECONDARY benchmark)

Fits preprocessors strictly on training partitions, computes comprehensive clinical metrics,
evaluates gene-level ClinGen leakage impact, saves model artifacts, and runs SHAP explanations.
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
from sklearn.linear_model import LogisticRegression
from sklearn.ensemble import RandomForestClassifier
from xgboost import XGBClassifier
from sklearn.metrics import (
    accuracy_score, precision_score, recall_score, f1_score,
    roc_auc_score, average_precision_score, confusion_matrix
)
import shap

parquet_path = "data/processed/clinvar/clinvar_training_candidates.parquet"
models_dir = "models"
os.makedirs(models_dir, exist_ok=True)

df = pd.read_parquet(parquet_path)
print(f"Loaded {len(df)} variants from {parquet_path}.")

# 1. Feature Definition & Biological Hygiene
# Biological correction: Only mark frameshift if consequence is frameshift_variant
df["is_coding_frameshift"] = (df["consequence_severity"] == "frameshift_variant").astype(int)
df["is_inframe_indel"] = (df["consequence_severity"].isin(["inframe_deletion", "inframe_insertion"])).astype(int)

numerical_features = [
    "ref_len", "alt_len", "indel_length_delta", "is_snv", "gc_content_ref",
    "is_coding_frameshift", "is_inframe_indel", "clingen_is_definitive",
    "sift_score", "polyphen_score", "gnomad_af"
]

categorical_features = [
    "transition_transversion", "variant_type", "clingen_moi"
]

all_model_features = numerical_features + categorical_features
print(f"Model feature count: {len(all_model_features)} ({len(numerical_features)} num, {len(categorical_features)} cat)")

def get_preprocessor(scale_numeric=True):
    num_pipe = Pipeline([
        ("imputer", SimpleImputer(strategy="median")),
        ("scaler", StandardScaler() if scale_numeric else "passthrough")
    ])
    cat_pipe = Pipeline([
        ("imputer", SimpleImputer(strategy="constant", fill_value="Missing")),
        ("encoder", OneHotEncoder(handle_unknown="ignore", sparse_output=False))
    ])
    return ColumnTransformer([
        ("num", num_pipe, numerical_features),
        ("cat", cat_pipe, categorical_features)
    ])

def evaluate_predictions(y_true, y_pred, y_prob):
    cm = confusion_matrix(y_true, y_pred)
    tn, fp, fn, tp = cm.ravel()
    spec = tn / (tn + fp) if (tn + fp) > 0 else 0.0
    sens = tp / (tp + fn) if (tp + fn) > 0 else 0.0
    prec = precision_score(y_true, y_pred, zero_division=0)
    f1 = f1_score(y_true, y_pred, zero_division=0)
    acc = accuracy_score(y_true, y_pred)
    roc_auc = roc_auc_score(y_true, y_prob)
    pr_auc = average_precision_score(y_true, y_prob)
    return {
        "accuracy": round(float(acc), 4),
        "precision": round(float(prec), 4),
        "recall_sensitivity": round(float(sens), 4),
        "specificity": round(float(spec), 4),
        "f1_score": round(float(f1), 4),
        "roc_auc": round(float(roc_auc), 4),
        "pr_auc": round(float(pr_auc), 4),
        "confusion_matrix": {
            "true_negatives": int(tn),
            "false_positives": int(fp),
            "false_negatives": int(fn),
            "true_positives": int(tp)
        }
    }

results = {
    "evaluation_split_2_gene_held_out": {},
    "evaluation_split_1_variant_disjoint": {},
    "feature_ablation_variant_only_gene_held_out": {}
}

# ==============================================================================
# EVALUATION 1: Split 2 (Gene-Held-Out — PRIMARY Generalization Benchmark)
# ==============================================================================
print("\n" + "="*70)
print("RUNNING EVALUATION 1: SPLIT 2 (GENE-HELD-OUT — PRIMARY BENCHMARK)")
print("="*70)

train_mask_2 = df["split_gene_held_out"] == "train"
test_mask_2 = df["split_gene_held_out"] == "test"

X_train_2 = df.loc[train_mask_2, all_model_features]
y_train_2 = df.loc[train_mask_2, "target_label"].values
X_test_2 = df.loc[test_mask_2, all_model_features]
y_test_2 = df.loc[test_mask_2, "target_label"].values

print(f"Train size: {len(X_train_2)} (Pos: {sum(y_train_2==1)}, Neg: {sum(y_train_2==0)})")
print(f"Test size:  {len(X_test_2)} (Pos: {sum(y_test_2==1)}, Neg: {sum(y_test_2==0)})")

# Fit preprocessors strictly on training fold
prep_lr_2 = get_preprocessor(scale_numeric=True)
prep_tree_2 = get_preprocessor(scale_numeric=False)

X_train_lr_2 = prep_lr_2.fit_transform(X_train_2)
X_test_lr_2 = prep_lr_2.transform(X_test_2)

X_train_tree_2 = prep_tree_2.fit_transform(X_train_2)
X_test_tree_2 = prep_tree_2.transform(X_test_2)

feature_names_transformed = prep_tree_2.get_feature_names_out()

# Model 1: Logistic Regression
print("\nTraining Logistic Regression...")
lr_model = LogisticRegression(class_weight="balanced", max_iter=1000, random_state=42)
lr_model.fit(X_train_lr_2, y_train_2)
lr_pred_2 = lr_model.predict(X_test_lr_2)
lr_prob_2 = lr_model.predict_proba(X_test_lr_2)[:, 1]
results["evaluation_split_2_gene_held_out"]["LogisticRegression"] = evaluate_predictions(y_test_2, lr_pred_2, lr_prob_2)
print("Logistic Regression Results:", results["evaluation_split_2_gene_held_out"]["LogisticRegression"])

# Model 2: Random Forest
print("\nTraining Random Forest...")
rf_model = RandomForestClassifier(n_estimators=150, max_depth=10, class_weight="balanced", random_state=42, n_jobs=-1)
rf_model.fit(X_train_tree_2, y_train_2)
rf_pred_2 = rf_model.predict(X_test_tree_2)
rf_prob_2 = rf_model.predict_proba(X_test_tree_2)[:, 1]
results["evaluation_split_2_gene_held_out"]["RandomForest"] = evaluate_predictions(y_test_2, rf_pred_2, rf_prob_2)
print("Random Forest Results:", results["evaluation_split_2_gene_held_out"]["RandomForest"])

# Model 3: XGBoost
print("\nTraining XGBoost...")
scale_pos_weight = sum(y_train_2 == 0) / sum(y_train_2 == 1)
xgb_model = XGBClassifier(
    n_estimators=150, max_depth=6, learning_rate=0.08,
    scale_pos_weight=scale_pos_weight, eval_metric="logloss",
    random_state=42, n_jobs=-1
)
xgb_model.fit(X_train_tree_2, y_train_2)
xgb_pred_2 = xgb_model.predict(X_test_tree_2)
xgb_prob_2 = xgb_model.predict_proba(X_test_tree_2)[:, 1]
results["evaluation_split_2_gene_held_out"]["XGBoost"] = evaluate_predictions(y_test_2, xgb_pred_2, xgb_prob_2)
print("XGBoost Results:", results["evaluation_split_2_gene_held_out"]["XGBoost"])

# Save primary models
joblib.dump(xgb_model, os.path.join(models_dir, "xgboost_gene_heldout.joblib"))
joblib.dump(prep_tree_2, os.path.join(models_dir, "preprocessor_gene_heldout.joblib"))
joblib.dump(rf_model, os.path.join(models_dir, "random_forest_gene_heldout.joblib"))
joblib.dump(lr_model, os.path.join(models_dir, "logistic_regression_gene_heldout.joblib"))
print(f"Saved primary models and preprocessor to {models_dir}/")

# ==============================================================================
# EVALUATION 2: Split 1 (Variant-Disjoint — SECONDARY Benchmark)
# ==============================================================================
print("\n" + "="*70)
print("RUNNING EVALUATION 2: SPLIT 1 (VARIANT-DISJOINT — SECONDARY BENCHMARK)")
print("="*70)

train_mask_1 = df["split_variant_disjoint"] == "train"
test_mask_1 = df["split_variant_disjoint"] == "test"

X_train_1 = df.loc[train_mask_1, all_model_features]
y_train_1 = df.loc[train_mask_1, "target_label"].values
X_test_1 = df.loc[test_mask_1, all_model_features]
y_test_1 = df.loc[test_mask_1, "target_label"].values

prep_lr_1 = get_preprocessor(scale_numeric=True)
prep_tree_1 = get_preprocessor(scale_numeric=False)

X_train_lr_1 = prep_lr_1.fit_transform(X_train_1)
X_test_lr_1 = prep_lr_1.transform(X_test_1)
X_train_tree_1 = prep_tree_1.fit_transform(X_train_1)
X_test_tree_1 = prep_tree_1.transform(X_test_1)

# LR on Split 1
lr_1 = LogisticRegression(class_weight="balanced", max_iter=1000, random_state=42)
lr_1.fit(X_train_lr_1, y_train_1)
results["evaluation_split_1_variant_disjoint"]["LogisticRegression"] = evaluate_predictions(
    y_test_1, lr_1.predict(X_test_lr_1), lr_1.predict_proba(X_test_lr_1)[:, 1]
)

# RF on Split 1
rf_1 = RandomForestClassifier(n_estimators=150, max_depth=10, class_weight="balanced", random_state=42, n_jobs=-1)
rf_1.fit(X_train_tree_1, y_train_1)
results["evaluation_split_1_variant_disjoint"]["RandomForest"] = evaluate_predictions(
    y_test_1, rf_1.predict(X_test_tree_1), rf_1.predict_proba(X_test_tree_1)[:, 1]
)

# XGBoost on Split 1
xgb_1 = XGBClassifier(
    n_estimators=150, max_depth=6, learning_rate=0.08,
    scale_pos_weight=1.0, eval_metric="logloss",
    random_state=42, n_jobs=-1
)
xgb_1.fit(X_train_tree_1, y_train_1)
results["evaluation_split_1_variant_disjoint"]["XGBoost"] = evaluate_predictions(
    y_test_1, xgb_1.predict(X_test_tree_1), xgb_1.predict_proba(X_test_tree_1)[:, 1]
)
print("XGBoost Split 1 Results:", results["evaluation_split_1_variant_disjoint"]["XGBoost"])

# ==============================================================================
# SUB-EXPERIMENT: Feature Ablation (Excluding Gene-Level ClinGen Features)
# ==============================================================================
print("\n" + "="*70)
print("RUNNING SUB-EXPERIMENT: VARIANT-LEVEL ONLY ABLATION ON GENE-HELD-OUT")
print("="*70)

var_only_num = [f for f in numerical_features if not f.startswith("clingen_")]
var_only_cat = [f for f in categorical_features if not f.startswith("clingen_")]

var_only_prep = ColumnTransformer([
    ("num", Pipeline([("imp", SimpleImputer(strategy="median")), ("passthrough", "passthrough")]), var_only_num),
    ("cat", Pipeline([("imp", SimpleImputer(strategy="constant", fill_value="Missing")), ("enc", OneHotEncoder(handle_unknown="ignore", sparse_output=False))]), var_only_cat)
])

X_train_var_2 = var_only_prep.fit_transform(df.loc[train_mask_2, var_only_num + var_only_cat])
X_test_var_2 = var_only_prep.transform(df.loc[test_mask_2, var_only_num + var_only_cat])

xgb_var_only = XGBClassifier(
    n_estimators=150, max_depth=6, learning_rate=0.08,
    scale_pos_weight=scale_pos_weight, eval_metric="logloss",
    random_state=42, n_jobs=-1
)
xgb_var_only.fit(X_train_var_2, y_train_2)
results["feature_ablation_variant_only_gene_held_out"]["XGBoost_VariantLevelOnly"] = evaluate_predictions(
    y_test_2, xgb_var_only.predict(X_test_var_2), xgb_var_only.predict_proba(X_test_var_2)[:, 1]
)
print("XGBoost Variant-Only Results:", results["feature_ablation_variant_only_gene_held_out"]["XGBoost_VariantLevelOnly"])

# ==============================================================================
# SHAP EXPLAINABILITY ON THE PRIMARY GENE-HELD-OUT MODEL
# ==============================================================================
print("\n" + "="*70)
print("COMPUTING SHAP FEATURE IMPORTANCE CONTRIBUTIONS")
print("="*70)

# Use TreeExplainer on XGBoost
explainer = shap.TreeExplainer(xgb_model)
# Sample 500 test instances for fast and accurate SHAP representation
sample_test_idx = np.random.choice(len(X_test_tree_2), size=min(500, len(X_test_tree_2)), replace=False)
X_test_sample = X_test_tree_2[sample_test_idx]

shap_values = explainer.shap_values(X_test_sample)
mean_abs_shap = np.mean(np.abs(shap_values), axis=0)

shap_df = pd.DataFrame({
    "feature": feature_names_transformed,
    "mean_abs_shap": mean_abs_shap
}).sort_values("mean_abs_shap", ascending=False)

print("\nTop 12 Features by Mean |SHAP Value|:")
print(shap_df.head(12).to_string(index=False))

shap_output = {
    "top_features_ranked": shap_df.to_dict(orient="records"),
    "num_features_evaluated": len(feature_names_transformed),
    "sample_size_evaluated": len(sample_test_idx)
}
results["shap_explainability"] = shap_output

# Save JSON results
metrics_path = "data/analysis/evaluation_metrics.json"
with open(metrics_path, "w", encoding="utf-8") as f:
    json.dump(results, f, indent=2)
print(f"\nSaved evaluation metrics to {metrics_path}")

print("=== Training, Evaluation & SHAP Completed Successfully! ===")
