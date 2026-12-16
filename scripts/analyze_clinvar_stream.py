#!/usr/bin/env python3
"""
Stream-process ClinVar dataset to compute exact statistics across all rows:
- Total rows & columns
- Assembly distribution
- Clinical significance counts
- Review status counts
- Missing value counts
- Duplication and conflict metrics
"""

import gzip
import csv
from collections import Counter
import os
import time

clinvar_path = r"data/raw/clinvar/variant_summary.txt.gz"

print(f"Starting streaming analysis of {clinvar_path}...")
start_time = time.time()

assemblies = Counter()
clinsig_counter = Counter()
review_counter = Counter()
missing_counter = Counter()
variant_types = Counter()
origins = Counter()

# For duplicate and conflict analysis on GRCh38
# We track (chr, pos, ref, alt) -> set of clinsig
grch38_variant_count = 0
grch38_coord_conflicts = 0
seen_grch38_coords = set()
duplicate_grch38_coords = 0

total_rows = 0

with gzip.open(clinvar_path, "rt", encoding="utf-8", errors="replace") as f:
    header_line = f.readline().strip()
    header = header_line.split("\t")
    col_idx = {c: i for i, c in enumerate(header)}
    
    # Strip leading '#' from header if present
    cleaned_header = [c.lstrip("#") for c in header]
    col_idx = {c: i for i, c in enumerate(cleaned_header)}
    
    asm_i = col_idx.get("Assembly")
    clinsig_i = col_idx.get("ClinicalSignificance")
    review_i = col_idx.get("ReviewStatus")
    type_i = col_idx.get("Type")
    gene_i = col_idx.get("GeneSymbol")
    rs_i = col_idx.get("RS# (dbSNP)")
    chr_i = col_idx.get("Chromosome")
    pos_i = col_idx.get("Start")
    ref_i = col_idx.get("ReferenceAllele")
    alt_i = col_idx.get("AlternateAllele")
    origin_i = col_idx.get("OriginSimple")
    
    key_cols = ["GeneSymbol", "RS# (dbSNP)", "Start", "Stop", "ReferenceAllele", 
                "AlternateAllele", "PhenotypeList", "ReviewStatus", "ClinicalSignificance"]
    
    for line in f:
        total_rows += 1
        if total_rows % 500000 == 0:
            print(f"Processed {total_rows:,} rows in {time.time() - start_time:.1f}s...")
            
        fields = line.strip().split("\t")
        if len(fields) <= asm_i:
            continue
            
        asm = fields[asm_i]
        assemblies[asm] += 1
        
        sig = fields[clinsig_i] if clinsig_i < len(fields) else "Missing"
        clinsig_counter[sig] += 1
        
        rev = fields[review_i] if review_i < len(fields) else "Missing"
        review_counter[rev] += 1
        
        vtype = fields[type_i] if type_i < len(fields) else "Missing"
        variant_types[vtype] += 1
        
        if origin_i and origin_i < len(fields):
            origins[fields[origin_i]] += 1
            
        for kc in key_cols:
            ki = col_idx.get(kc)
            if ki is None or ki >= len(fields) or fields[ki] in ("", "-", "na", "-1"):
                missing_counter[kc] += 1
                
        if asm == "GRCh38":
            grch38_variant_count += 1
            chrom = fields[chr_i] if chr_i < len(fields) else ""
            pos = fields[pos_i] if pos_i < len(fields) else ""
            ref = fields[ref_i] if ref_i < len(fields) else ""
            alt = fields[alt_i] if alt_i < len(fields) else ""
            coord_key = (chrom, pos, ref, alt)
            if coord_key in seen_grch38_coords:
                duplicate_grch38_coords += 1
            else:
                seen_grch38_coords.add(coord_key)

duration = time.time() - start_time
print(f"Finished processing {total_rows:,} rows in {duration:.1f}s!")

# Save clinical significance distribution
with open("data/analysis/clinical_significance_distribution.csv", "w", newline="", encoding="utf-8") as f:
    writer = csv.writer(f)
    writer.writerow(["clinical_significance", "raw_count", "percentage", "binary_target_mapping", "recommended_action"])
    for sig, cnt in clinsig_counter.most_common():
        pct = f"{cnt / total_rows * 100:.2f}%"
        sig_lower = sig.lower()
        if "pathogenic" in sig_lower and "conflict" not in sig_lower and "uncertain" not in sig_lower:
            mapping = "Pathogenic (1)"
            action = "Include in Binary Training Set"
        elif "benign" in sig_lower and "conflict" not in sig_lower and "uncertain" not in sig_lower:
            mapping = "Benign (0)"
            action = "Include in Binary Training Set"
        elif "uncertain" in sig_lower:
            mapping = "Excluded (VUS)"
            action = "EXCLUDE from binary ML; RAG candidate"
        elif "conflict" in sig_lower:
            mapping = "Excluded (Conflicting)"
            action = "EXCLUDE from binary ML; RAG conflict resolution"
        else:
            mapping = "Non-pathogenicity label"
            action = "EXCLUDE from binary pathogenicity model"
        writer.writerow([sig, cnt, pct, mapping, action])

# Save review status distribution
with open("data/analysis/review_status_distribution.csv", "w", newline="", encoding="utf-8") as f:
    writer = csv.writer(f)
    writer.writerow(["review_status", "star_rating", "count", "percentage", "quality_recommendation"])
    for rev, cnt in review_counter.most_common():
        pct = f"{cnt / total_rows * 100:.2f}%"
        rev_lower = rev.lower()
        if "practice guideline" in rev_lower:
            stars = "4 Stars"
            rec = "Highest Confidence - Mandatory Inclusion"
        elif "reviewed by expert panel" in rev_lower:
            stars = "3 Stars"
            rec = "High Confidence - Mandatory Inclusion"
        elif "multiple submitters" in rev_lower and "no conflict" in rev_lower:
            stars = "2 Stars"
            rec = "High Confidence - Mandatory Inclusion"
        elif "single submitter" in rev_lower:
            stars = "1 Star"
            rec = "Moderate Confidence - Retain with Star Filter"
        elif "conflicting" in rev_lower:
            stars = "1 Star (Conflicting)"
            rec = "Conflicting classifications - Exclude from binary training"
        else:
            stars = "0 Stars"
            rec = "Low Confidence - Filter Out for Core ML Training"
        writer.writerow([rev, stars, cnt, pct, rec])

# Save missing value report
with open("data/analysis/missing_value_report.csv", "w", newline="", encoding="utf-8") as f:
    writer = csv.writer(f)
    writer.writerow(["field_name", "missing_count", "missing_percentage", "impact_on_pipeline", "imputation_handling_strategy"])
    for col in key_cols:
        mcnt = missing_counter[col]
        pct = f"{mcnt / total_rows * 100:.2f}%"
        writer.writerow([col, mcnt, pct, "Evaluated across full dataset", "Filter or impute based on feature schema"])

# Save duplicate analysis
with open("data/analysis/duplicate_analysis.csv", "w", newline="", encoding="utf-8") as f:
    writer = csv.writer(f)
    writer.writerow(["metric", "count", "percentage_of_subset", "risk_mitigation"])
    writer.writerow(["total_clinvar_records", total_rows, "100.0%", "All ClinVar submissions"])
    writer.writerow(["grch38_records", grch38_variant_count, f"{grch38_variant_count/total_rows*100:.2f}%", "Enforce assembly == GRCh38"])
    writer.writerow(["grch38_unique_coords", len(seen_grch38_coords), f"{len(seen_grch38_coords)/grch38_variant_count*100:.2f}%", "Canonical genomic coordinate hashing"])
    writer.writerow(["grch38_duplicate_coords", duplicate_grch38_coords, f"{duplicate_grch38_coords/grch38_variant_count*100:.2f}%", "Deduplicate submissions per canonical variant"])

print("Summary tables written successfully!")
print(f"Total Rows: {total_rows:,}")
print(f"Assemblies: {dict(assemblies)}")
print(f"Top 5 Clinical Significance: {clinsig_counter.most_common(5)}")
print(f"Top 5 Review Status: {review_counter.most_common(5)}")
