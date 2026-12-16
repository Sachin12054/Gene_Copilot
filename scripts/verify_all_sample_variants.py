import gzip
import pandas as pd

clinvar_path = "data/raw/clinvar/variant_summary.txt.gz"
vcf_path = "data/processed/inference/sample_patient_grch38.vcf"

# Parse sample VCF
vcf_records = []
with open(vcf_path) as f:
    for line in f:
        if line.startswith("#"):
            continue
        p = line.strip().split("\t")
        chrom = p[0].replace("chr", "")
        pos = int(p[1])
        vid = p[2]
        ref = p[3]
        alts = p[4].split(",")
        for alt in alts:
            vcf_records.append({
                "chrom": chrom,
                "pos": pos,
                "rs_id": vid if vid.startswith("rs") else None,
                "ref": ref,
                "alt": alt,
                "variant_id": f"{chrom}-{pos}-{ref}-{alt}"
            })

print(f"Total VCF candidate variants: {len(vcf_records)}")

# Query ClinVar GRCh38 for each variant
print("Scanning ClinVar GRCh38 for exact coordinate/allele matches...")
matches = {}
with gzip.open(clinvar_path, "rt", encoding="utf-8", errors="replace") as f:
    header = f.readline().strip().split("\t")
    col = {c.lstrip("#"): i for i, c in enumerate(header)}
    asm_i = col["Assembly"]
    chr_i = col["Chromosome"]
    pos_i = col["PositionVCF"]
    ref_i = col["ReferenceAlleleVCF"]
    alt_i = col["AlternateAlleleVCF"]
    sig_i = col["ClinicalSignificance"]
    name_i = col["Name"]
    gene_i = col["GeneSymbol"]
    rs_i = col["RS# (dbSNP)"]
    rev_i = col["ReviewStatus"]
    
    for line in f:
        p = line.strip().split("\t")
        if p[asm_i] != "GRCh38":
            continue
        c = p[chr_i]
        try:
            pos = int(p[pos_i])
        except:
            continue
        ref = p[ref_i]
        alt = p[alt_i]
        key = f"{c}-{pos}-{ref}-{alt}"
        for vr in vcf_records:
            if vr["variant_id"] == key:
                matches[key] = {
                    "gene": p[gene_i],
                    "name": p[name_i],
                    "sig": p[sig_i],
                    "rs_id": p[rs_i],
                    "review": p[rev_i]
                }

print("\n=== MATCHING AUDIT FOR ALL SAMPLE VCF VARIANTS ===")
for vr in vcf_records:
    k = vr["variant_id"]
    if k in matches:
        m = matches[k]
        print(f"\n[FOUND IN CLINVAR] {k}:")
        print(f"  VCF rs_id: {vr['rs_id']} | ClinVar rs_id: rs{m['rs_id']}")
        print(f"  Gene: {m['gene']} | HGVS: {m['name']}")
        print(f"  Significance: {m['sig']} | Review: {m['review']}")
    else:
        print(f"\n[NO CLINVAR GRCh38 MATCH] {k} (rs_id: {vr['rs_id']})")
