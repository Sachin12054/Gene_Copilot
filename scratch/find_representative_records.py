vcf_path = "data/analyses/run_56b0abac3fbd/clinvar_20261011_papu.vcf"

targets = ["Pathogenic", "Benign", "Likely_benign", "Uncertain_significance"]
found_records = {}

with open(vcf_path, "r", encoding="utf-8", errors="replace") as f:
    for line in f:
        if line.startswith("#"):
            continue
        parts = line.strip().split("\t")
        info = parts[7]
        info_dict = dict(item.split("=", 1) if "=" in item else (item, True) for item in info.split(";"))
        sig = info_dict.get("CLNSIG")
        if sig in targets and sig not in found_records:
            found_records[sig] = {
                "chrom": parts[0],
                "pos": parts[1],
                "id": parts[2],
                "ref": parts[3],
                "alt": parts[4],
                "geneinfo": info_dict.get("GENEINFO"),
                "mc": info_dict.get("MC"),
                "rs": info_dict.get("RS"),
                "clnsig": sig,
                "clnrevstat": info_dict.get("CLNREVSTAT")
            }
        if len(found_records) == len(targets):
            break

for sig, r in found_records.items():
    print(f"\n--- {sig} ---")
    for k, v in r.items():
        print(f"  {k}: {v}")
