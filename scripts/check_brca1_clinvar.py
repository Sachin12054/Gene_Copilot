import gzip

clinvar_path = "data/raw/clinvar/variant_summary.txt.gz"

print("Searching for rs886040024 in ClinVar...")
found = []
with gzip.open(clinvar_path, "rt", encoding="utf-8", errors="replace") as f:
    header = f.readline().strip().split("\t")
    for line in f:
        if "886040024" in line:
            found.append(line.strip().split("\t"))
            if len(found) >= 5:
                break

print(f"Header columns count: {len(header)}")
col_map = {c.lstrip("#"): i for i, c in enumerate(header)}
print(f"Assembly index: {col_map.get('Assembly')}")
print(f"PositionVCF index: {col_map.get('PositionVCF')}")
print(f"ReferenceAlleleVCF index: {col_map.get('ReferenceAlleleVCF')}")
print(f"AlternateAlleleVCF index: {col_map.get('AlternateAlleleVCF')}")

for row in found:
    print("\n--- FOUND ROW ---")
    print(f"AlleleID: {row[col_map.get('AlleleID', 0)]}")
    print(f"Name: {row[col_map.get('Name', 2)]}")
    print(f"Gene: {row[col_map.get('GeneSymbol', 4)]}")
    print(f"ClinicalSignificance: {row[col_map.get('ClinicalSignificance', 6)]}")
    print(f"RS#: {row[col_map.get('RS# (dbSNP)', 9)]}")
    print(f"Assembly: {row[col_map.get('Assembly', 16)]}")
    print(f"Chr: {row[col_map.get('Chromosome', 18)]}")
    print(f"Start: {row[col_map.get('Start', 19)]}, Stop: {row[col_map.get('Stop', 20)]}")
    print(f"PositionVCF: {row[col_map.get('PositionVCF', 31)]}")
    print(f"ReferenceAlleleVCF: {row[col_map.get('ReferenceAlleleVCF', 32)]}")
    print(f"AlternateAlleleVCF: {row[col_map.get('AlternateAlleleVCF', 33)]}")
    print(f"ReviewStatus: {row[col_map.get('ReviewStatus', 24)]}")
