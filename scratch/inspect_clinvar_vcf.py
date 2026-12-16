vcf_path = "data/analyses/run_56b0abac3fbd/clinvar_20261011_papu.vcf"

header_lines = []
data_lines = 0
sample_lines = []

with open(vcf_path, "r", encoding="utf-8", errors="replace") as f:
    for line in f:
        if line.startswith("##"):
            header_lines.append(line.strip())
        elif line.startswith("#CHROM"):
            chrom_line = line.strip()
        else:
            data_lines += 1
            if len(sample_lines) < 5:
                sample_lines.append(line.strip())

print(f"Header lines: {len(header_lines)}")
print(f"CHROM line: {chrom_line}")
print(f"Data lines: {data_lines}")
print("\nFirst 3 header lines:")
for l in header_lines[:3]:
    print(" ", l)

print("\nClinVar metadata in header:")
for l in header_lines:
    if "clinvar" in l.lower() or "source" in l.lower() or "fileDate" in l.lower():
        print(" ", l)

print("\nSample record columns:")
parts = chrom_line.split("\t")
print(f"Columns ({len(parts)}): {parts}")
