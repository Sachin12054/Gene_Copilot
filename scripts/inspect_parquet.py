#!/usr/bin/env python3
import pandas as pd

df = pd.read_parquet("data/processed/clinvar/clinvar_training_candidates.parquet")
print("Dataset Shape:", df.shape)
print("\nTarget Label Distribution:")
print(df["target_label"].value_counts())

print("\nStars Distribution:")
print(df["stars"].value_counts())

print("\nVariant Types:")
print(df["variant_type"].value_counts())

print("\nClinGen Gene Validity Counts:")
print(df["clingen_gene_validity"].value_counts())

print("\nSplit 1: Variant-Disjoint:")
print(df["split_variant_disjoint"].value_counts())

print("\nSplit 2: Gene-Held-Out:")
print(df["split_gene_held_out"].value_counts())

print("\nSplit 3: Temporal Split:")
print(df["split_temporal"].value_counts())

# Overlap checks
train_vars = set(df[df["split_variant_disjoint"] == "train"]["variant_id_norm"])
test_vars = set(df[df["split_variant_disjoint"] == "test"]["variant_id_norm"])
train_genes_1 = set(df[df["split_variant_disjoint"] == "train"]["gene_symbol"])
test_genes_1 = set(df[df["split_variant_disjoint"] == "test"]["gene_symbol"])

train_genes_2 = set(df[df["split_gene_held_out"] == "train"]["gene_symbol"])
test_genes_2 = set(df[df["split_gene_held_out"] == "test"]["gene_symbol"])

print("\n--- LEAKAGE AUDIT ---")
print(f"Split 1 (Variant-Disjoint) Variant Overlap: {len(train_vars.intersection(test_vars))}")
print(f"Split 1 (Variant-Disjoint) Gene Overlap: {len(train_genes_1.intersection(test_genes_1))} (Expected: genes shared across train/test)")
print(f"Split 2 (Gene-Held-Out) Variant Overlap: {len(set(df[df['split_gene_held_out']=='train']['variant_id_norm']).intersection(set(df[df['split_gene_held_out']=='test']['variant_id_norm'])))}")
print(f"Split 2 (Gene-Held-Out) Gene Overlap: {len(train_genes_2.intersection(test_genes_2))} (Strictly 0!)")

# Temporal overlap
temp_train_vars = set(df[df["split_temporal"] == "train_historical"]["variant_id_norm"])
temp_test_vars = set(df[df["split_temporal"] == "test_prospective"]["variant_id_norm"])
print(f"Split 3 (Temporal) Variant Overlap: {len(temp_train_vars.intersection(temp_test_vars))}")
