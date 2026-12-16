#!/usr/bin/env python3
"""
Inspect all existing files and paths in the GeneCopilot AI workspace.
"""
import os
import gzip
import hashlib
import json

files_to_check = [
    r"Dataset\variant_summary.txt.gz",
    r"data\raw\clinvar\variant_summary.txt.gz",
    r"scripts\vep_annotator.py",
    r"scripts\pubmed_retriever.py",
    r"scripts\copy_and_validate_clinvar.py",
    r"data\raw\clingen\gene_disease_validity.csv",
    r"data\processed\evidence\clingen_gene_disease_validity_normalized.csv",
    r"data\processed\annotations\vep_sample_annotation.json",
    r"data\processed\annotations\gnomad_sample_frequencies.json",
    r"data\external\pubmed\pubmed_sample_results.json",
    r"data\metadata\dataset_manifest.json",
    r"data\analysis\clinvar_dataset_analysis.md",
    r"data\analysis\clinical_significance_distribution.csv",
    r"data\analysis\review_status_distribution.csv",
    r"data\analysis\missing_value_report.csv",
    r"data\analysis\duplicate_analysis.csv",
    r"data\analysis\proposed_feature_schema.csv",
    r"data\analysis\proposed_filtering_strategy.md",
    r"data\analysis\dataset_setup_report.md",
    r"data\analysis\evaluation_design_plan.md"
]

print("=== WORKSPACE FILE AUDIT ===")
results = {}
for rel_path in files_to_check:
    full_path = os.path.abspath(rel_path)
    exists = os.path.exists(rel_path)
    if exists:
        size = os.path.getsize(rel_path)
        results[rel_path] = {"exists": True, "size": size, "path": full_path}
        print(f"[FOUND] {rel_path} ({size:,} bytes)")
    else:
        results[rel_path] = {"exists": False}
        print(f"[MISSING] {rel_path}")

# Specifically check ClinVar gzip integrity in data/raw/clinvar/
clinvar_target = r"data\raw\clinvar\variant_summary.txt.gz"
if os.path.exists(clinvar_target):
    try:
        with gzip.open(clinvar_target, "rt", encoding="utf-8", errors="replace") as f:
            h = f.readline()
            r = f.readline()
            print(f"\nClinVar GZIP Integrity: OK. Header cols: {len(h.split('\t'))}")
    except Exception as e:
        print(f"\nClinVar GZIP Error: {e}")
