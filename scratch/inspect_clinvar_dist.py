from collections import Counter

vcf_path = "data/analyses/run_56b0abac3fbd/clinvar_20261011_papu.vcf"

clnsig_counts = Counter()
clnrevstat_counts = Counter()
mc_counts = Counter()
genes = set()
has_rs = 0
total = 0

with open(vcf_path, "r", encoding="utf-8", errors="replace") as f:
    for line in f:
        if line.startswith("#"):
            continue
        total += 1
        parts = line.strip().split("\t")
        info = parts[7]
        info_dict = {}
        for item in info.split(";"):
            if "=" in item:
                k, v = item.split("=", 1)
                info_dict[k] = v
            else:
                info_dict[item] = True
        
        clnsig = info_dict.get("CLNSIG", "MISSING")
        clnsig_counts[clnsig] += 1
        clnrevstat = info_dict.get("CLNREVSTAT", "MISSING")
        clnrevstat_counts[clnrevstat] += 1
        
        geneinfo = info_dict.get("GENEINFO")
        if geneinfo:
            genes.add(geneinfo.split(":")[0])
            
        mc = info_dict.get("MC")
        if mc:
            mc_term = mc.split("|")[-1]
            mc_counts[mc_term] += 1
            
        if "RS" in info_dict or (parts[2].startswith("rs")):
            has_rs += 1

print(f"Total variants: {total}")
print(f"Variants with RS: {has_rs}")
print(f"Distinct genes: {len(genes)}")
print("\nCLNSIG distribution:")
for sig, cnt in clnsig_counts.most_common(10):
    print(f"  {sig}: {cnt}")

print("\nCLNREVSTAT distribution:")
for rev, cnt in clnrevstat_counts.most_common(5):
    print(f"  {rev}: {cnt}")

print("\nTop 5 MC consequence terms:")
for mc, cnt in mc_counts.most_common(5):
    print(f"  {mc}: {cnt}")
