import pandas as pd

df = pd.read_parquet("data/processed/clinvar/clinvar_training_candidates.parquet")

print("Overall target_label distribution:")
print(df["target_label"].value_counts())

print("\nis_snv distribution:")
print(df["is_snv"].value_counts())

print("\nCross-tab of is_snv vs target_label:")
ct = pd.crosstab(df["is_snv"], df["target_label"], margins=True)
print(ct)
print("\nPercentage pathogenic by is_snv:")
print(pd.crosstab(df["is_snv"], df["target_label"], normalize="index") * 100)

print("\nCross-tab of variant_type vs target_label:")
print(pd.crosstab(df["variant_type"], df["target_label"], margins=True))
print(pd.crosstab(df["variant_type"], df["target_label"], normalize="index") * 100)
