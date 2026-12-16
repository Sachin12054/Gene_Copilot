import os
import json
import pandas as pd
import numpy as np

# 1. Inspect training candidates
train_path = "data/processed/clinvar/clinvar_training_candidates.parquet"
df_train = pd.read_parquet(train_path)
print("=== 1. TRAINING DATASET AUDIT ===")
print("Training dataset shape:", df_train.shape)
print("Target label distribution:", df_train["target_label"].value_counts().to_dict())
print("is_snv distribution:", df_train["is_snv"].value_counts().to_dict())
print("Pathogenicity rate by is_snv in training:")
print(df_train.groupby("is_snv")["target_label"].mean().to_dict())
print("\nConsequence severity top 10:")
print(df_train["consequence_severity"].value_counts().head(10).to_dict())
print("Pathogenicity rate by top consequences:")
print(df_train.groupby("consequence_severity")["target_label"].agg(['count', 'mean']).sort_values('count', ascending=False).head(10).to_dict())

# 2. Inspect run_c5c0d1af5de6
run_json = "data/analyses/run_c5c0d1af5de6/clinvar_20261011_papu_prioritized.json"
with open(run_json, "r", encoding="utf-8") as f:
    data = json.load(f)
cands = data.get("ranked_candidates", [])
df_run = pd.DataFrame(cands)

print("\n=== 2. RUN C5C0D1AF5DE6 DATASET AUDIT ===")
print("Run c5c0d1af5de6 candidate count:", len(df_run))
print("ClinVar CLNSIG distribution:")
print(df_run["clinvar_clnsig"].value_counts().dropna().to_dict())
print("is_snv distribution:", df_run["is_snv"].value_counts().to_dict())

# 3. Training/Test overlap
train_variants = set(df_train["variant_id_norm"])
run_variants = set(df_run["variant_id_norm"])
overlap_variants = train_variants.intersection(run_variants)
print("\n=== 3. TRAIN / RUN OVERLAP ===")
print(f"Total run variants: {len(run_variants)}")
print(f"Total train variants: {len(train_variants)}")
print(f"Direct variant_id_norm overlap: {len(overlap_variants)} ({len(overlap_variants)/len(run_variants)*100:.2f}%)")

train_genes = set(df_train["gene_symbol"].dropna())
run_genes = set(df_run["gene_symbol"].dropna())
overlap_genes = train_genes.intersection(run_genes)
print(f"Total run genes: {len(run_genes)}, train genes: {len(train_genes)}, overlap: {len(overlap_genes)}")

# 4. Feature and Score Analysis on run_c5c0d1af5de6
print("\n=== 4. MODEL SCORES BY BIOLOGICAL CATEGORY ===")
print("Mean score by is_snv:")
for is_snv, grp in df_run.groupby("is_snv"):
    snv_type = "SNV" if is_snv == 1 else "Indel/Non-SNV"
    print(f"  {snv_type} (n={len(grp)}): Mean={grp['prioritization_score'].mean():.4f}, Median={grp['prioritization_score'].median():.4f}")

# Coding vs Non-Coding
coding_terms = ["missense_variant", "frameshift_variant", "inframe_deletion", "inframe_insertion", "stop_gained", "splice_donor_variant", "splice_acceptor_variant", "initiator_codon_variant"]
df_run["is_coding"] = df_run["consequence"].apply(lambda c: 1 if c in coding_terms else 0)
print("\nMean score by Coding vs Non-Coding:")
for is_c, grp in df_run.groupby("is_coding"):
    c_type = "Coding" if is_c == 1 else "Non-Coding"
    print(f"  {c_type} (n={len(grp)}): Mean={grp['prioritization_score'].mean():.4f}, Median={grp['prioritization_score'].median():.4f}")

# Cross-tab: is_snv vs is_coding
print("\nMean score by SNV/Indel x Coding/Non-Coding:")
ct = df_run.groupby(["is_snv", "is_coding"])["prioritization_score"].agg(['count', 'mean', 'median'])
print(ct)

# ClinVar Pathogenic vs Benign in run_c5c0d1af5de6
def categorize_clnsig(sig):
    if not sig:
        return "Unknown"
    s = str(sig).lower()
    if "pathogenic" in s and "conflict" not in s:
        return "Pathogenic"
    elif "benign" in s and "conflict" not in s:
        return "Benign"
    elif "uncertain" in s or "vus" in s:
        return "VUS"
    elif "conflict" in s:
        return "Conflicting"
    return "Other"

df_run["clnsig_cat"] = df_run["clinvar_clnsig"].apply(categorize_clnsig)
print("\nPerformance / Scores across ClinVar categories:")
print(df_run.groupby("clnsig_cat")["prioritization_score"].agg(['count', 'mean', 'median']))

# Cross-tab of ClinVar Pathogenic/Benign across SNV and Indels
print("\nClinVar Categories by SNV/Indel:")
for cat in ["Pathogenic", "Benign", "VUS"]:
    sub = df_run[df_run["clnsig_cat"] == cat]
    if len(sub) > 0:
        print(f"\n--- ClinVar {cat} (Total n={len(sub)}) ---")
        for is_snv, grp in sub.groupby("is_snv"):
            st = "SNV" if is_snv == 1 else "Indel"
            print(f"  {st} (n={len(grp)}): Score Mean={grp['prioritization_score'].mean():.4f}, Median={grp['prioritization_score'].median():.4f}, >=0.5: {(grp['prioritization_score'] >= 0.5).mean()*100:.1f}%")

# 5. Top SHAP Feature frequencies
shap_counts = {}
shap_impacts = {}
for c in cands:
    for f in c.get("top_shap_features", []):
        fn = f["feature"]
        sv = f["shap_log_odds"]
        shap_counts[fn] = shap_counts.get(fn, 0) + 1
        shap_impacts.setdefault(fn, []).append(sv)

print("\n=== 5. TOP SHAP DRIVER FREQUENCY & MEAN LOG-ODDS IMPACT ===")
for fn, cnt in sorted(shap_counts.items(), key=lambda x: x[1], reverse=True)[:10]:
    vals = shap_impacts[fn]
    print(f"  {fn}: appears in top 3 for {cnt}/{len(cands)} ({cnt/len(cands)*100:.1f}%) variants | Mean SHAP: {np.mean(vals):+.4f} (range: {np.min(vals):+.4f} to {np.max(vals):+.4f})")
