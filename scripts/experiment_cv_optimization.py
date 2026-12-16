#!/usr/bin/env python3
"""
scripts/experiment_cv_optimization.py
-------------------------------------
Phase 1 & 2: Rigorous Leakage-Safe Model & Feature Exploration
Evaluates candidate features and models strictly using 5-Fold GroupKFold
grouped by `gene_symbol` on the training partition (7,832 variants, 2,123 genes).

NO TEST DATA is used for model selection, feature engineering, or tuning.
"""

import os
import sys
import json
import time
import numpy as np
import pandas as pd
from sklearn.model_selection import GroupKFold
from sklearn.pipeline import Pipeline
from sklearn.compose import ColumnTransformer
from sklearn.impute import SimpleImputer
from sklearn.preprocessing import StandardScaler, OneHotEncoder
from sklearn.linear_model import LogisticRegression
from sklearn.ensemble import (
    RandomForestClassifier, ExtraTreesClassifier,
    HistGradientBoostingClassifier, StackingClassifier, VotingClassifier
)
from xgboost import XGBClassifier
from sklearn.metrics import (
    accuracy_score, precision_score, recall_score, f1_score,
    roc_auc_score, average_precision_score, confusion_matrix, balanced_accuracy_score
)

def evaluate_metrics(y_true, y_prob, threshold=0.5):
    y_pred = (y_prob >= threshold).astype(int)
    cm = confusion_matrix(y_true, y_pred)
    tn, fp, fn, tp = cm.ravel()
    spec = tn / (tn + fp) if (tn + fp) > 0 else 0.0
    sens = tp / (tp + fn) if (tp + fn) > 0 else 0.0
    prec = precision_score(y_true, y_pred, zero_division=0)
    f1 = f1_score(y_true, y_pred, zero_division=0)
    acc = accuracy_score(y_true, y_pred)
    bal_acc = balanced_accuracy_score(y_true, y_pred)
    roc_auc = roc_auc_score(y_true, y_prob)
    pr_auc = average_precision_score(y_true, y_prob)
    return {
        "accuracy": acc,
        "balanced_accuracy": bal_acc,
        "precision": prec,
        "recall": sens,
        "specificity": spec,
        "f1": f1,
        "roc_auc": roc_auc,
        "pr_auc": pr_auc,
        "tn": int(tn),
        "fp": int(fp),
        "fn": int(fn),
        "tp": int(tp)
    }

def find_best_threshold(y_true, y_prob, metric="balanced_accuracy", min_recall=0.70):
    best_thresh = 0.5
    best_val = -1.0
    for t in np.linspace(0.20, 0.80, 61):
        m = evaluate_metrics(y_true, y_prob, threshold=t)
        if m["recall"] >= min_recall:
            target = m[metric]
            if target > best_val:
                best_val = target
                best_thresh = t
    return best_thresh

# 1. Load data
df = pd.read_parquet("data/processed/clinvar/clinvar_training_candidates.parquet")
train_mask = df["split_gene_held_out"] == "train"
train_df = df[train_mask].copy().reset_index(drop=True)

print(f"Loaded training data: {len(train_df)} variants, {train_df['gene_symbol'].nunique()} genes.")
print(f"Target distribution: {train_df['target_label'].value_counts().to_dict()}")

# Feature Sets definition
def prepare_features(data):
    d = data.copy()
    # Sequence / Indel refinements
    d["ref_len"] = d["ref"].apply(len)
    d["alt_len"] = d["alt"].apply(len)
    d["indel_length_delta"] = d["alt_len"] - d["ref_len"]
    d["abs_indel_len"] = d["indel_length_delta"].abs()
    d["is_snv"] = ((d["ref_len"] == 1) & (d["alt_len"] == 1)).astype(int)
    d["is_insertion"] = (d["alt_len"] > d["ref_len"]).astype(int)
    d["is_deletion"] = (d["ref_len"] > d["alt_len"]).astype(int)
    d["is_frameshift_candidate"] = ((d["indel_length_delta"] % 3 != 0) & (d["is_snv"] == 0)).astype(int)
    d["is_inframe_candidate"] = ((d["indel_length_delta"] % 3 == 0) & (d["is_snv"] == 0)).astype(int)
    
    d["gc_content_ref"] = d["ref"].apply(lambda r: (r.count("G") + r.count("C")) / len(r))
    d["gc_content_alt"] = d["alt"].apply(lambda a: (a.count("G") + a.count("C")) / len(a))
    d["gc_delta"] = d["gc_content_alt"] - d["gc_content_ref"]
    
    # Missingness indicators
    d["sift_missing"] = d["sift_score"].isna().astype(int)
    d["polyphen_missing"] = d["polyphen_score"].isna().astype(int)
    d["gnomad_missing"] = d["gnomad_af"].isna().astype(int)
    
    # Coding flags from consequence if available
    d["is_coding_frameshift"] = (d["consequence_severity"] == "frameshift_variant").astype(int)
    d["is_inframe_indel"] = (d["consequence_severity"].isin(["inframe_deletion", "inframe_insertion"])).astype(int)
    
    return d

train_df = prepare_features(train_df)

# Feature Schemas
# Schema 0: Exact 14 Baseline features
schema_baseline = {
    "num": [
        "ref_len", "alt_len", "indel_length_delta", "is_snv", "gc_content_ref",
        "is_coding_frameshift", "is_inframe_indel", "clingen_is_definitive",
        "sift_score", "polyphen_score", "gnomad_af"
    ],
    "cat": ["transition_transversion", "variant_type", "clingen_moi"]
}

# Schema 1: Baseline + missingness indicators + full ClinGen gene validity
schema_enhanced = {
    "num": [
        "ref_len", "alt_len", "indel_length_delta", "abs_indel_len",
        "is_snv", "is_insertion", "is_deletion", "is_frameshift_candidate", "is_inframe_candidate",
        "gc_content_ref", "gc_content_alt", "gc_delta",
        "clingen_is_definitive",
        "sift_missing", "polyphen_missing", "gnomad_missing",
        "sift_score", "polyphen_score", "gnomad_af"
    ],
    "cat": ["transition_transversion", "variant_type", "clingen_moi", "clingen_gene_validity"]
}

# 5-Fold GroupKFold on gene_symbol
gkf = GroupKFold(n_splits=5)
groups = train_df["gene_symbol"].values
y_all = train_df["target_label"].values

def run_group_cv(model_fn, schema, scale_numeric=False):
    num_cols = schema["num"]
    cat_cols = schema["cat"]
    
    oof_probs = np.zeros(len(train_df))
    fold_metrics = []
    train_metrics = []
    
    start_t = time.time()
    for fold, (trn_idx, val_idx) in enumerate(gkf.split(train_df, y_all, groups)):
        # Data splits
        X_tr = train_df.iloc[trn_idx][num_cols + cat_cols]
        y_tr = y_all[trn_idx]
        X_va = train_df.iloc[val_idx][num_cols + cat_cols]
        y_va = y_all[val_idx]
        
        # Verify strict zero gene leakage in fold
        tr_genes = set(train_df.iloc[trn_idx]["gene_symbol"])
        va_genes = set(train_df.iloc[val_idx]["gene_symbol"])
        assert len(tr_genes.intersection(va_genes)) == 0, f"Fold {fold} gene leakage!"
        
        # Preprocessor fit ONLY on training fold
        num_pipe = Pipeline([
            ("imp", SimpleImputer(strategy="median")),
            ("scale", StandardScaler() if scale_numeric else "passthrough")
        ])
        cat_pipe = Pipeline([
            ("imp", SimpleImputer(strategy="constant", fill_value="Missing")),
            ("enc", OneHotEncoder(handle_unknown="ignore", sparse_output=False))
        ])
        prep = ColumnTransformer([
            ("num", num_pipe, num_cols),
            ("cat", cat_pipe, cat_cols)
        ])
        
        X_tr_trans = prep.fit_transform(X_tr)
        X_va_trans = prep.transform(X_va)
        
        # Train model
        model = model_fn(fold)
        model.fit(X_tr_trans, y_tr)
        
        # Predictions
        val_probs = model.predict_proba(X_va_trans)[:, 1]
        trn_probs = model.predict_proba(X_tr_trans)[:, 1]
        oof_probs[val_idx] = val_probs
        
        fold_metrics.append(evaluate_metrics(y_va, val_probs))
        train_metrics.append(evaluate_metrics(y_tr, trn_probs))
        
    elapsed = time.time() - start_t
    overall_oof = evaluate_metrics(y_all, oof_probs)
    
    mean_val_acc = np.mean([m["accuracy"] for m in fold_metrics])
    std_val_acc = np.std([m["accuracy"] for m in fold_metrics])
    mean_trn_acc = np.mean([m["accuracy"] for m in train_metrics])
    
    mean_val_roc = np.mean([m["roc_auc"] for m in fold_metrics])
    mean_val_pr = np.mean([m["pr_auc"] for m in fold_metrics])
    mean_val_f1 = np.mean([m["f1"] for m in fold_metrics])
    mean_val_sens = np.mean([m["recall"] for m in fold_metrics])
    mean_val_spec = np.mean([m["specificity"] for m in fold_metrics])
    
    return {
        "oof_metrics": overall_oof,
        "oof_probs": oof_probs,
        "cv_mean_accuracy": mean_val_acc,
        "cv_std_accuracy": std_val_acc,
        "cv_mean_roc_auc": mean_val_roc,
        "cv_mean_pr_auc": mean_val_pr,
        "cv_mean_f1": mean_val_f1,
        "cv_mean_recall": mean_val_sens,
        "cv_mean_specificity": mean_val_spec,
        "train_mean_accuracy": mean_trn_acc,
        "train_val_gap": mean_trn_acc - mean_val_acc,
        "elapsed_sec": elapsed
    }

print("\n--- Starting Benchmark & Candidate Evaluations ---")

experiments = {}

# 1. Baseline Model on Baseline Features
print("\n[1/7] Evaluating Baseline XGBoost (14 features, max_depth=6, lr=0.08, n_est=150)...")
res_base = run_group_cv(
    lambda f: XGBClassifier(n_estimators=150, max_depth=6, learning_rate=0.08, eval_metric="logloss", random_state=42+f, n_jobs=4),
    schema_baseline,
    scale_numeric=False
)
experiments["Baseline_XGBoost_14feat"] = res_base
print(f"  CV Acc: {res_base['cv_mean_accuracy']:.4f} (+/- {res_base['cv_std_accuracy']:.4f}) | ROC-AUC: {res_base['cv_mean_roc_auc']:.4f} | Train Gap: {res_base['train_val_gap']:.4f}")

# 2. Logistic Regression Baseline
print("\n[2/7] Evaluating Regularized Logistic Regression (14 features)...")
res_lr = run_group_cv(
    lambda f: LogisticRegression(C=0.1, max_iter=1000, random_state=42+f),
    schema_baseline,
    scale_numeric=True
)
experiments["Baseline_LogisticRegression"] = res_lr
print(f"  CV Acc: {res_lr['cv_mean_accuracy']:.4f} (+/- {res_lr['cv_std_accuracy']:.4f}) | ROC-AUC: {res_lr['cv_mean_roc_auc']:.4f} | Train Gap: {res_lr['train_val_gap']:.4f}")

# 3. Random Forest Baseline
print("\n[3/7] Evaluating Random Forest (14 features, max_depth=10, n_est=150)...")
res_rf = run_group_cv(
    lambda f: RandomForestClassifier(n_estimators=150, max_depth=10, random_state=42+f, n_jobs=4),
    schema_baseline,
    scale_numeric=False
)
experiments["RandomForest_14feat"] = res_rf
print(f"  CV Acc: {res_rf['cv_mean_accuracy']:.4f} (+/- {res_rf['cv_std_accuracy']:.4f}) | ROC-AUC: {res_rf['cv_mean_roc_auc']:.4f} | Train Gap: {res_rf['train_val_gap']:.4f}")

# 4. XGBoost with Enhanced Features (Schema 1)
print("\n[4/7] Evaluating XGBoost with Enhanced Features (missingness + ClinGen validity + indels)...")
res_xgb_enh = run_group_cv(
    lambda f: XGBClassifier(n_estimators=200, max_depth=4, learning_rate=0.05, subsample=0.8, colsample_bytree=0.8, eval_metric="logloss", random_state=42+f, n_jobs=4),
    schema_enhanced,
    scale_numeric=False
)
experiments["XGBoost_EnhancedFeatures_Depth4"] = res_xgb_enh
print(f"  CV Acc: {res_xgb_enh['cv_mean_accuracy']:.4f} (+/- {res_xgb_enh['cv_std_accuracy']:.4f}) | ROC-AUC: {res_xgb_enh['cv_mean_roc_auc']:.4f} | Train Gap: {res_xgb_enh['train_val_gap']:.4f}")

# 5. Regularized XGBoost (Preventing Overfitting, deeper exploration)
print("\n[5/7] Evaluating Regularized XGBoost (Depth 3, colsample=0.7, reg_alpha=1.0, reg_lambda=3.0)...")
res_xgb_reg = run_group_cv(
    lambda f: XGBClassifier(
        n_estimators=300, max_depth=3, learning_rate=0.03,
        subsample=0.8, colsample_bytree=0.7, min_child_weight=5,
        reg_alpha=1.0, reg_lambda=3.0, gamma=0.5,
        eval_metric="logloss", random_state=42+f, n_jobs=4
    ),
    schema_enhanced,
    scale_numeric=False
)
experiments["XGBoost_Regularized_Depth3"] = res_xgb_reg
print(f"  CV Acc: {res_xgb_reg['cv_mean_accuracy']:.4f} (+/- {res_xgb_reg['cv_std_accuracy']:.4f}) | ROC-AUC: {res_xgb_reg['cv_mean_roc_auc']:.4f} | Train Gap: {res_xgb_reg['train_val_gap']:.4f}")

# 6. Extra Trees Classifier on Enhanced Features
print("\n[6/7] Evaluating Extra Trees Classifier (n_est=250, max_depth=12, min_samples_leaf=4)...")
res_et = run_group_cv(
    lambda f: ExtraTreesClassifier(n_estimators=250, max_depth=12, min_samples_leaf=4, random_state=42+f, n_jobs=4),
    schema_enhanced,
    scale_numeric=False
)
experiments["ExtraTrees_EnhancedFeatures"] = res_et
print(f"  CV Acc: {res_et['cv_mean_accuracy']:.4f} (+/- {res_et['cv_std_accuracy']:.4f}) | ROC-AUC: {res_et['cv_mean_roc_auc']:.4f} | Train Gap: {res_et['train_val_gap']:.4f}")

# 7. HistGradientBoostingClassifier (native categorical & missing value support)
print("\n[7/7] Evaluating HistGradientBoostingClassifier (max_depth=5, l2_regularization=2.0)...")
res_hgb = run_group_cv(
    lambda f: HistGradientBoostingClassifier(max_iter=200, max_depth=5, learning_rate=0.04, l2_regularization=2.0, random_state=42+f),
    schema_enhanced,
    scale_numeric=False
)
experiments["HistGradientBoosting_Enhanced"] = res_hgb
print(f"  CV Acc: {res_hgb['cv_mean_accuracy']:.4f} (+/- {res_hgb['cv_std_accuracy']:.4f}) | ROC-AUC: {res_hgb['cv_mean_roc_auc']:.4f} | Train Gap: {res_hgb['train_val_gap']:.4f}")

# Summary comparison table
print("\n" + "=" * 100)
print(f"{'Experiment Model':<35} | {'CV Acc':<12} | {'ROC-AUC':<8} | {'PR-AUC':<8} | {'Recall':<8} | {'Spec':<8} | {'Train Gap':<10}")
print("-" * 100)
for name, res in experiments.items():
    print(f"{name:<35} | {res['cv_mean_accuracy']:.4f}±{res['cv_std_accuracy']:.3f} | {res['cv_mean_roc_auc']:.4f}   | {res['cv_mean_pr_auc']:.4f}   | {res['cv_mean_recall']:.4f}   | {res['cv_mean_specificity']:.4f}   | {res['train_val_gap']:.4f}")

# Save results
out_data = {
    name: {
        "cv_mean_accuracy": r["cv_mean_accuracy"],
        "cv_std_accuracy": r["cv_std_accuracy"],
        "cv_mean_roc_auc": r["cv_mean_roc_auc"],
        "cv_mean_pr_auc": r["cv_mean_pr_auc"],
        "cv_mean_f1": r["cv_mean_f1"],
        "cv_mean_recall": r["cv_mean_recall"],
        "cv_mean_specificity": r["cv_mean_specificity"],
        "train_mean_accuracy": r["train_mean_accuracy"],
        "train_val_gap": r["train_val_gap"],
        "elapsed_sec": r["elapsed_sec"],
        "oof_metrics": r["oof_metrics"]
    }
    for name, r in experiments.items()
}

with open("data/analysis/cv_exploration_results.json", "w", encoding="utf-8") as f:
    json.dump(out_data, f, indent=2)

print("\nSaved CV results to data/analysis/cv_exploration_results.json")
