#!/usr/bin/env python3
"""
Inspect assemblies and sample valid variants from ClinVar
"""
import gzip
from collections import Counter

clinvar_path = r"data/raw/clinvar/variant_summary.txt.gz"

assemblies = Counter()
total_rows = 0

sample_grch38 = []
sample_grch37 = []

with gzip.open(clinvar_path, "rt", encoding="utf-8", errors="replace") as f:
    header = f.readline().strip().split("\t")
    col_idx = {c: i for i, c in enumerate(header)}
    print(f"Total columns: {len(header)}")
    print(f"Assembly column index: {col_idx.get('Assembly')}")
    
    assembly_idx = col_idx.get("Assembly")
    rs_idx = col_idx.get("RS# (dbSNP)")
    gene_idx = col_idx.get("GeneSymbol")
    clinsig_idx = col_idx.get("ClinicalSignificance")
    revstat_idx = col_idx.get("ReviewStatus")
    name_idx = col_idx.get("Name")
    type_idx = col_idx.get("Type")
    chr_idx = col_idx.get("Chromosome")
    pos_idx = col_idx.get("Start")
    ref_idx = col_idx.get("ReferenceAllele")
    alt_idx = col_idx.get("AlternateAllele")
    
    for line in f:
        total_rows += 1
        fields = line.strip().split("\t")
        if len(fields) <= assembly_idx:
            continue
        asm = fields[assembly_idx]
        assemblies[asm] += 1
        
        # Check if row has valid rsID, gene, review status >= 1 star, pathogenicity
        rs = fields[rs_idx] if rs_idx < len(fields) else "-1"
        gene = fields[gene_idx] if gene_idx < len(fields) else ""
        clinsig = fields[clinsig_idx] if clinsig_idx < len(fields) else ""
        rev = fields[revstat_idx] if revstat_idx < len(fields) else ""
        
        if asm == "GRCh38" and rs != "-1" and rs != "" and len(sample_grch38) < 15:
            sample_grch38.append({
                "rs": f"rs{rs}" if not rs.startswith("rs") else rs,
                "gene": gene,
                "clinsig": clinsig,
                "review": rev,
                "name": fields[name_idx],
                "type": fields[type_idx],
                "chr": fields[chr_idx],
                "pos": fields[pos_idx],
                "ref": fields[ref_idx],
                "alt": fields[alt_idx],
                "assembly": "GRCh38"
            })
            
        if asm == "GRCh37" and rs != "-1" and rs != "" and len(sample_grch37) < 5:
            sample_grch37.append({
                "rs": f"rs{rs}" if not rs.startswith("rs") else rs,
                "gene": gene,
                "clinsig": clinsig,
                "assembly": "GRCh37"
            })
            
        if total_rows >= 200000:  # Sample first 200,000 rows for distribution speed
            break

print(f"\nAssembly distribution in first {total_rows} rows:")
for asm, count in assemblies.most_common():
    print(f"  {asm}: {count} ({count/total_rows*100:.2f}%)")

print("\nSample GRCh38 variants found:")
for s in sample_grch38[:10]:
    print(s)
