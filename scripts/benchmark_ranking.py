"""
scripts/benchmark_ranking.py
----------------------------
Synthetic Candidate Variant Prioritization Ranking Benchmark.

IMPORTANT METHODOLOGICAL NOTES:
- This is a synthetic spike-in simulation: 50 cases, each comprising 1 known pathogenic
  variant spiked among 19 known benign test variants from the gene-held-out test split (20 variants/case).
- Recall@20 = 100.0% is a mathematical consequence of cohort size = 20, NOT a clinical claim.
- The clinically informative metrics are Recall@1 (44%), Recall@5 (74%), and Median Rank (#2).
- Real-world clinical whole-exome sequencing contains 20,000+ background variants and sequencing noise;
  this synthetic benchmark evaluates algorithmic ranking power against curated benign comparators only.
"""

import os
import sys
import numpy as np
import pandas as pd
import joblib

sys.path.insert(0, os.getcwd())

def run_ranking_benchmark():
    print("Loading candidate dataset and model...")
    df = pd.read_parquet("data/processed/clinvar/clinvar_training_candidates.parquet")
    preprocessor = joblib.load("models/preprocessor_gene_heldout.joblib")
    model = joblib.load("models/xgboost_gene_heldout.joblib")

    # Add derived coding indel features if not present
    if "is_coding_frameshift" not in df.columns:
        df["is_coding_frameshift"] = df.get("is_frameshift_candidate", 0).fillna(0).astype(int)
    if "is_inframe_indel" not in df.columns:
        df["is_inframe_indel"] = ((df["variant_type"].isin(["Insertion", "Deletion"])) & (df["indel_length_delta"] % 3 == 0)).astype(int)

    # Filter to test set variants (split 2 gene-held-out test set)
    test_df = df[df["split_gene_held_out"] == "test"].copy()
    pathogenic_pool = test_df[test_df["target_label"] == 1].reset_index(drop=True)
    benign_pool = test_df[test_df["target_label"] == 0].reset_index(drop=True)

    print(f"Test pool: {len(pathogenic_pool)} pathogenic, {len(benign_pool)} benign.")

    np.random.seed(42)
    n_cases = 50
    candidates_per_case = 20

    case_ranks = []
    
    # Feature columns expected by preprocessor
    feat_cols = [
        "ref_len", "alt_len", "indel_length_delta", "is_snv", "gc_content_ref",
        "is_coding_frameshift", "is_inframe_indel", "clingen_is_definitive",
        "sift_score", "polyphen_score", "gnomad_af",
        "transition_transversion", "variant_type", "clingen_moi"
    ]

    for i in range(n_cases):
        # 1 causal variant
        causal = pathogenic_pool.sample(n=1, random_state=42 + i)
        # 19 background benign variants
        background = benign_pool.sample(n=candidates_per_case - 1, random_state=1000 + i)
        
        cohort = pd.concat([causal, background]).reset_index(drop=True)
        cohort_feats = cohort[feat_cols].copy()
        
        # Transform and score
        X_trans = preprocessor.transform(cohort_feats)
        scores = model.predict_proba(X_trans)[:, 1]
        cohort["score"] = scores
        
        # Rank descending
        ranked = cohort.sort_values(by="score", ascending=False).reset_index(drop=True)
        
        # Find position of causal variant (target_label == 1)
        causal_pos = ranked[ranked["target_label"] == 1].index[0] + 1  # 1-indexed rank
        case_ranks.append(causal_pos)

    case_ranks = np.array(case_ranks)
    r1 = np.mean(case_ranks <= 1)
    r5 = np.mean(case_ranks <= 5)
    r10 = np.mean(case_ranks <= 10)
    r20 = np.mean(case_ranks <= 20)
    mrr = np.mean(1.0 / case_ranks)

    results = {
        "num_cases": n_cases,
        "candidates_per_case": candidates_per_case,
        "recall_at_1": float(round(r1, 4)),
        "recall_at_5": float(round(r5, 4)),
        "recall_at_10": float(round(r10, 4)),
        "recall_at_20": float(round(r20, 4)),
        "mean_reciprocal_rank": float(round(mrr, 4)),
        "mean_rank": float(round(np.mean(case_ranks), 2)),
        "median_rank": float(np.median(case_ranks))
    }

    print("\n--- Candidate Ranking Benchmark Results ---")
    for k, v in results.items():
        print(f"  {k}: {v}")
    
    return results

if __name__ == "__main__":
    run_ranking_benchmark()
