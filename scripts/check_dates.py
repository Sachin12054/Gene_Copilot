#!/usr/bin/env python3
"""
Inspect LastEvaluated date formats in ClinVar GRCh38
"""
import gzip
from collections import Counter

clinvar_path = "data/raw/clinvar/variant_summary.txt.gz"

dates = Counter()
count = 0

with gzip.open(clinvar_path, "rt", encoding="utf-8", errors="replace") as f:
    header = f.readline().strip().split("\t")
    cleaned = [c.lstrip("#") for c in header]
    date_i = cleaned.index("LastEvaluated")
    asm_i = cleaned.index("Assembly")
    
    for line in f:
        fields = line.strip().split("\t")
        if len(fields) <= asm_i or fields[asm_i] != "GRCh38":
            continue
        dt = fields[date_i] if date_i < len(fields) else ""
        if dt and dt not in ("-", "na"):
            # Check year (last 4 chars or token)
            parts = dt.split()
            year = parts[-1] if len(parts) > 0 else dt
            if len(year) == 4 and year.isdigit():
                dates[year] += 1
            else:
                dates["other_fmt"] += 1
        else:
            dates["missing"] += 1
        count += 1
        if count >= 300000:
            break

print("LastEvaluated distribution in first 300,000 GRCh38 rows:")
for y, c in sorted(dates.items()):
    print(f"  {y}: {c:,}")
