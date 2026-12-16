import json
import pandas as pd
import numpy as np

train_df = pd.read_parquet("data/processed/clinvar/clinvar_training_candidates.parquet")
train_df["is_coding_frameshift"] = (train_df["consequence_severity"] == "frameshift_variant").astype(int)
train_df["is_inframe_indel"] = (train_df["consequence_severity"].isin(["inframe_deletion", "inframe_insertion"])).astype(int)

with open("data/processed/inference/sample_patient_grch38_prioritized.json") as f:
    inf_data = json.load(f)
inf_df = pd.DataFrame(inf_data["ranked_candidates"])

features_meta = [
    {"name": "ref_len", "source": "Direct VCF Sequence", "inf_avail": "YES (100% offline)"},
    {"name": "alt_len", "source": "Direct VCF Sequence", "inf_avail": "YES (100% offline)"},
    {"name": "indel_length_delta", "source": "Direct VCF Sequence", "inf_avail": "YES (100% offline)"},
    {"name": "is_snv", "source": "Direct VCF Sequence", "inf_avail": "YES (100% offline)"},
    {"name": "gc_content_ref", "source": "Direct VCF Sequence", "inf_avail": "YES (100% offline)"},
    {"name": "transition_transversion", "source": "Direct VCF Sequence", "inf_avail": "YES (100% offline)"},
    {"name": "variant_type", "source": "Direct VCF Sequence / ClinVar", "inf_avail": "YES (100% offline)"},
    {"name": "clingen_is_definitive", "source": "ClinGen KB Curation (2026-10-09)", "inf_avail": "YES (100% local lookup)"},
    {"name": "clingen_moi", "source": "ClinGen KB Curation (2026-10-09)", "inf_avail": "YES (100% local lookup)"},
    {"name": "consequence_severity", "source": "Ensembl VEP REST API (Release 112)", "inf_avail": "CONDITIONAL (cache or API)"},
    {"name": "is_coding_frameshift", "source": "VEP consequence_severity", "inf_avail": "CONDITIONAL (requires VEP)"},
    {"name": "is_inframe_indel", "source": "VEP consequence_severity", "inf_avail": "CONDITIONAL (requires VEP)"},
    {"name": "sift_score", "source": "Ensembl VEP / dbNSFP", "inf_avail": "CONDITIONAL (requires VEP)"},
    {"name": "polyphen_score", "source": "Ensembl VEP / dbNSFP", "inf_avail": "CONDITIONAL (requires VEP)"},
    {"name": "gnomad_af", "source": "gnomAD v3/v4 colocated", "inf_avail": "CONDITIONAL (requires VEP/gnomAD)"}
]

print("=== FEATURE COVERAGE AUDIT: TRAINING COHORT (N=10,000) ===")
train_report = []
for fm in features_meta:
    fn = fm["name"]
    series = train_df[fn]
    # Check nulls (distinguish NaN from uncurated/empty)
    null_count = int(series.isna().sum())
    non_null_count = int(len(series) - null_count)
    pct = round((non_null_count / len(series)) * 100, 2)
    train_report.append({
        "feature": fn,
        "total_variants": len(series),
        "non_missing": non_null_count,
        "missing": null_count,
        "coverage_pct": pct,
        "source": fm["source"],
        "inference_availability": fm["inf_avail"]
    })
    print(f"{fn:<25} | Non-missing: {non_null_count:>5} ({pct:>6.2f}%) | Missing: {null_count:>5} | Source: {fm['source']}")

print("\n=== FEATURE COVERAGE AUDIT: SAMPLE INFERENCE PANEL (N=10) ===")
inf_report = []
for fm in features_meta:
    fn = fm["name"]
    if fn in inf_df.columns:
        series = inf_df[fn]
        null_count = int(series.isna().sum())
        non_null_count = int(len(series) - null_count)
        pct = round((non_null_count / len(series)) * 100, 2)
    else:
        null_count = 10
        non_null_count = 0
        pct = 0.0
    inf_report.append({
        "feature": fn,
        "total_variants": len(inf_df),
        "non_missing": non_null_count,
        "missing": null_count,
        "coverage_pct": pct,
        "source": fm["source"]
    })
    print(f"{fn:<25} | Non-missing: {non_null_count:>2} ({pct:>5.1f}%) | Missing: {null_count:>2}")

cov_results = {
    "training_coverage": train_report,
    "inference_coverage": inf_report
}

with open("data/analysis/annotation_coverage_data.json", "w", encoding="utf-8") as f:
    json.dump(cov_results, f, indent=2)

print("\nSaved annotation coverage data to data/analysis/annotation_coverage_data.json")
