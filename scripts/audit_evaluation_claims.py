import pandas as pd
import numpy as np

df = pd.read_parquet("data/processed/clinvar/clinvar_training_candidates.parquet")
print(f"Total rows in candidates parquet: {len(df)}")

print("\n1. DUPLICATE PHYSICAL VARIANTS CHECK:")
dup_var = df["variant_id_norm"].duplicated().sum()
print(f"Duplicate variant_id_norm count: {dup_var}")
assert dup_var == 0, "Duplicate physical variants exist in dataset!"

print("\n2. SPLIT ISOLATION AUDIT:")
# Split 2: Gene-Held-Out
train_2 = df[df["split_gene_held_out"] == "train"]
test_2 = df[df["split_gene_held_out"] == "test"]
train_2_vids = set(train_2["variant_id_norm"])
test_2_vids = set(test_2["variant_id_norm"])
var_overlap_2 = train_2_vids.intersection(test_2_vids)
print(f"Split 2 (Gene-Held-Out): Variant overlap: {len(var_overlap_2)}")
gene_overlap_2 = set(train_2["gene_symbol"]).intersection(set(test_2["gene_symbol"]))
print(f"Split 2 (Gene-Held-Out): Gene overlap: {len(gene_overlap_2)}")

# Split 1: Variant-Disjoint
train_1 = df[df["split_variant_disjoint"] == "train"]
test_1 = df[df["split_variant_disjoint"] == "test"]
var_overlap_1 = set(train_1["variant_id_norm"]).intersection(set(test_1["variant_id_norm"]))
print(f"Split 1 (Variant-Disjoint): Variant overlap: {len(var_overlap_1)}")

# Split 3: Temporal Split
print("\n3. TEMPORAL SPLIT AUDIT:")
if "split_temporal" in df.columns:
    print(df["split_temporal"].value_counts())
    print("eval_year summary by temporal split:")
    print(df.groupby("split_temporal")["eval_year"].describe())
    train_t = df[df["split_temporal"] == "train"]
    test_t = df[df["split_temporal"] == "test"]
    var_overlap_t = set(train_t["variant_id_norm"]).intersection(set(test_t["variant_id_norm"]))
    print(f"Temporal split variant overlap: {len(var_overlap_t)}")

print("\n4. TARGET LABELS & CLINICAL ASSERTION LOGIC AUDIT:")
print("Target label distribution:")
print(df["target_label"].value_counts())
print("\nReview status distribution:")
print(df["review_status"].value_counts())
print("\nStars distribution:")
print(df["stars"].value_counts())
