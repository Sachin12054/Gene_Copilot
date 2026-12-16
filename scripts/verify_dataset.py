#!/usr/bin/env python3
"""
Step 1: In-depth verification of clinvar_training_candidates.parquet
"""
import pandas as pd
import numpy as np

df = pd.read_parquet("data/processed/clinvar/clinvar_training_candidates.parquet")
print("=== DATASET VERIFICATION ===")
print("Row count:", len(df))
print("Column count:", len(df.columns))
print("Target label distribution:\n", df["target_label"].value_counts())
print("\nUnique normalized variants:", df["variant_id_norm"].nunique())
print("Unique genes:", df["gene_symbol"].nunique())
print("Unique chromosomes:", df["chrom"].nunique())

print("\nMissing values per column:")
missing = df.isnull().sum()
for col, cnt in missing[missing > 0].items():
    print(f"  {col}: {cnt} ({cnt/len(df)*100:.2f}%)")

print("\nSplit 1 (Variant-Disjoint) class balance:")
print(pd.crosstab(df["split_variant_disjoint"], df["target_label"]))

print("\nSplit 2 (Gene-Held-Out) class balance:")
print(pd.crosstab(df["split_gene_held_out"], df["target_label"]))

print("\nSplit 3 (Temporal) class balance:")
print(pd.crosstab(df["split_temporal"], df["target_label"]))
