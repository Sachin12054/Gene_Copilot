#!/usr/bin/env python3
"""
Stream-process ClinVar GRCh38 records to reconcile physical variants:
- Groups by (Chromosome, PositionVCF, ReferenceAlleleVCF, AlternateAlleleVCF)
- Resolves duplicate submissions and identifies label conflicts
- Evaluates review-star ratings (0 to 4 stars)
- Preserves source provenance (AlleleID, VariationID, RS#, GeneSymbol, LastEvaluated)
- Produces clean candidate pools for binary ML formulation
"""

import gzip
import os
import sys
import time
from collections import defaultdict, Counter

clinvar_path = "data/raw/clinvar/variant_summary.txt.gz"

STAR_MAP = {
    "practice guideline": 4,
    "reviewed by expert panel": 3,
    "criteria provided, multiple submitters, no conflicts": 2,
    "criteria provided, single submitter": 1,
    "criteria provided, conflicting classifications": 1,
    "no assertion criteria provided": 0,
    "no assertion provided": 0
}

def parse_stars(review_str):
    rev_clean = review_str.strip().lower()
    for k, v in STAR_MAP.items():
        if k in rev_clean:
            return v
    return 0

def classify_assertion(sig_str):
    s = sig_str.strip().lower()
    is_path = ("pathogenic" in s) and ("conflict" not in s) and ("uncertain" not in s)
    is_benign = ("benign" in s) and ("conflict" not in s) and ("uncertain" not in s)
    is_vus = "uncertain significance" in s
    is_conflict = "conflict" in s
    
    if is_conflict:
        return "conflict"
    if is_path and is_benign:
        return "conflict"
    if is_path:
        return "pathogenic"
    if is_benign:
        return "benign"
    if is_vus:
        return "vus"
    return "other"

print(f"Starting reconciliation of ClinVar GRCh38 physical variants from {clinvar_path}...")
start_time = time.time()

# physical_variant_key -> dict of aggregated metadata
# key: (chr, pos, ref, alt)
variants = {}

total_grch38 = 0
skipped_no_vcf = 0

with gzip.open(clinvar_path, "rt", encoding="utf-8", errors="replace") as f:
    header = f.readline().strip().split("\t")
    cleaned_header = [c.lstrip("#") for c in header]
    col = {c: i for i, c in enumerate(cleaned_header)}
    
    asm_i = col["Assembly"]
    chr_i = col["Chromosome"]
    pos_i = col["PositionVCF"]
    ref_i = col["ReferenceAlleleVCF"]
    alt_i = col["AlternateAlleleVCF"]
    sig_i = col["ClinicalSignificance"]
    rev_i = col["ReviewStatus"]
    gene_i = col["GeneSymbol"]
    gid_i = col["GeneID"]
    aid_i = col["AlleleID"]
    vid_i = col["VariationID"]
    rs_i = col["RS# (dbSNP)"]
    type_i = col["Type"]
    date_i = col["LastEvaluated"]
    
    row_count = 0
    for line in f:
        row_count += 1
        fields = line.strip().split("\t")
        if len(fields) <= asm_i or fields[asm_i] != "GRCh38":
            continue
            
        total_grch38 += 1
        
        pos = fields[pos_i] if pos_i < len(fields) else "na"
        ref = fields[ref_i] if ref_i < len(fields) else "na"
        alt = fields[alt_i] if alt_i < len(fields) else "na"
        chrom = fields[chr_i] if chr_i < len(fields) else "na"
        
        if pos in ("na", "-1", "") or ref in ("na", "-", "") or alt in ("na", "-", "") or chrom in ("na", ""):
            skipped_no_vcf += 1
            continue
            
        key = (chrom, pos, ref, alt)
        sig = fields[sig_i] if sig_i < len(fields) else ""
        rev = fields[rev_i] if rev_i < len(fields) else ""
        stars = parse_stars(rev)
        call_type = classify_assertion(sig)
        
        gene = fields[gene_i] if gene_i < len(fields) and fields[gene_i] not in ("-", "na") else ""
        gid = fields[gid_i] if gid_i < len(fields) and fields[gid_i] not in ("-", "-1") else ""
        aid = fields[aid_i] if aid_i < len(fields) else ""
        vid = fields[vid_i] if vid_i < len(fields) else ""
        rs = fields[rs_i] if rs_i < len(fields) and fields[rs_i] not in ("-1", "") else ""
        vtype = fields[type_i] if type_i < len(fields) else ""
        dt = fields[date_i] if date_i < len(fields) and fields[date_i] not in ("-", "na") else ""
        
        if key not in variants:
            variants[key] = {
                "calls": set([call_type]),
                "max_stars": stars,
                "gene": gene,
                "gene_id": gid,
                "allele_id": aid,
                "variation_id": vid,
                "rs_id": f"rs{rs}" if rs and not rs.startswith("rs") else rs,
                "var_type": vtype,
                "last_evaluated": dt,
                "submission_count": 1
            }
        else:
            entry = variants[key]
            entry["calls"].add(call_type)
            if stars > entry["max_stars"]:
                entry["max_stars"] = stars
            if not entry["gene"] and gene:
                entry["gene"] = gene
            if not entry["rs_id"] and rs:
                entry["rs_id"] = f"rs{rs}" if not rs.startswith("rs") else rs
            if dt and not entry["last_evaluated"]:
                entry["last_evaluated"] = dt
            entry["submission_count"] += 1
            
        if total_grch38 % 1000000 == 0:
            print(f"Read {total_grch38:,} GRCh38 rows -> {len(variants):,} unique physical variants in {time.time()-start_time:.1f}s...")

duration = time.time() - start_time
print(f"Finished reading in {duration:.1f}s! Total GRCh38 rows: {total_grch38:,}, Unique physical variants: {len(variants):,}, Skipped without VCF: {skipped_no_vcf:,}")

# Reconcile status counts
status_counts = Counter()
reconciled_stars_path = Counter()
reconciled_stars_benign = Counter()

for key, val in variants.items():
    calls = val["calls"]
    has_path = "pathogenic" in calls
    has_benign = "benign" in calls
    has_conflict = "conflict" in calls or (has_path and has_benign)
    has_vus = "vus" in calls
    
    if has_conflict:
        val["reconciled_label"] = "CONFLICT"
        status_counts["CONFLICT"] += 1
    elif has_path:
        val["reconciled_label"] = 1
        status_counts["PATHOGENIC_1"] += 1
        reconciled_stars_path[val["max_stars"]] += 1
    elif has_benign:
        val["reconciled_label"] = 0
        status_counts["BENIGN_0"] += 1
        reconciled_stars_benign[val["max_stars"]] += 1
    elif has_vus:
        val["reconciled_label"] = "VUS"
        status_counts["VUS"] += 1
    else:
        val["reconciled_label"] = "OTHER"
        status_counts["OTHER"] += 1

print("\nReconciled Physical Variant Status Counts:")
for st, cnt in status_counts.most_common():
    print(f"  {st}: {cnt:,} ({cnt/len(variants)*100:.2f}%)")

print("\nPathogenic (1) by Max Review Stars:")
for s in sorted(reconciled_stars_path.keys(), reverse=True):
    print(f"  {s} Stars: {reconciled_stars_path[s]:,}")

print("\nBenign (0) by Max Review Stars:")
for s in sorted(reconciled_stars_benign.keys(), reverse=True):
    print(f"  {s} Stars: {reconciled_stars_benign[s]:,}")
