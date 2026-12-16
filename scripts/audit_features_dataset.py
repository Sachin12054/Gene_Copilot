import pandas as pd
import numpy as np

df = pd.read_parquet('data/processed/clinvar/clinvar_training_candidates.parquet')
print(f"Total rows: {len(df)}, Total columns: {len(df.columns)}")
print("=" * 100)
print(f"{'Column Name':<32} | {'Dtype':<10} | {'Null Count':<12} | {'Sample Value'}")
print("-" * 100)
for col in df.columns:
    null_cnt = df[col].isnull().sum()
    null_pct = round(null_cnt / len(df) * 100, 2)
    sample_val = df[col].dropna().iloc[0] if null_cnt < len(df) else 'ALL_NULL'
    print(f"{col:<32} | {str(df[col].dtype):<10} | {null_cnt:>5} ({null_pct:>5.1f}%) | {str(sample_val)[:45]}")

print("\nTarget Label Distribution in Train/Test Split 2:")
train_mask = df["split_gene_held_out"] == "train"
test_mask = df["split_gene_held_out"] == "test"
print("Train target_label counts:\n", df.loc[train_mask, "target_label"].value_counts())
print("Test target_label counts:\n", df.loc[test_mask, "target_label"].value_counts())

print("\nNumber of unique genes in Train vs Test:")
print("Train genes:", df.loc[train_mask, "gene_symbol"].nunique())
print("Test genes: ", df.loc[test_mask, "gene_symbol"].nunique())

print("\nis_frameshift_candidate value_counts:")
print(df['is_frameshift_candidate'].value_counts())

print("\nconsequence_severity value_counts:")
print(df['consequence_severity'].value_counts(dropna=False))

c1 = (df['consequence_severity'] == 'frameshift_variant').astype(int)
print("\n(df['consequence_severity'] == 'frameshift_variant') value_counts:")
print(c1.value_counts())

c2 = (df['consequence_severity'].isin(['inframe_deletion', 'inframe_insertion'])).astype(int)
print("\ninframe_indel from consequence_severity value_counts:")
print(c2.value_counts())

print("\nvariant_type value_counts:")
print(df['variant_type'].value_counts())

print("\ntransition_transversion value_counts:")
print(df['transition_transversion'].value_counts())

print("\nclingen_gene_validity value_counts:")
print(df['clingen_gene_validity'].value_counts())

print("\nclingen_moi value_counts:")
print(df['clingen_moi'].value_counts())

