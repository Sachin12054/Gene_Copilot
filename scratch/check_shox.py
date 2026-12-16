import pandas as pd

df = pd.read_csv("data/processed/evidence/clingen_gene_disease_validity_normalized.csv")
shox = df[df["gene_symbol"].str.upper() == "SHOX"]
print(f"SHOX records in ClinGen: {len(shox)}")
for _, r in shox.iterrows():
    print(" ", r["gene_symbol"], "|", r["disease_label"], "|", r["classification"], "|", r["mode_of_inheritance"])
