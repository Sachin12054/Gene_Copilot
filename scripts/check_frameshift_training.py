import pandas as pd

df = pd.read_parquet("data/processed/clinvar/clinvar_training_candidates.parquet")
print("Total rows:", len(df))
print("consequence_severity value counts:")
print(df["consequence_severity"].value_counts(dropna=False).head(15))

df["is_coding_frameshift"] = (df["consequence_severity"] == "frameshift_variant").astype(int)
print("\nis_coding_frameshift in parquet:")
print(df["is_coding_frameshift"].value_counts())

df["is_inframe_indel"] = (df["consequence_severity"].isin(["inframe_deletion", "inframe_insertion"])).astype(int)
print("\nis_inframe_indel in parquet:")
print(df["is_inframe_indel"].value_counts())
