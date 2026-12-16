#!/usr/bin/env python3
"""
GeneCopilot AI - VEP Annotation Completion & Cache Script
---------------------------------------------------------
Annotates a benchmark panel of variants using polite, multi-threaded GET requests,
persists raw responses to data/processed/annotations/vep_cache.json,
computes annotation coverage, and updates data/processed/clinvar/clinvar_training_candidates.parquet.
"""

import os
import json
import time
import urllib.request
import urllib.error
import pandas as pd
from concurrent.futures import ThreadPoolExecutor, as_completed

cache_file = "data/processed/annotations/vep_cache.json"
parquet_file = "data/processed/clinvar/clinvar_training_candidates.parquet"

# Load existing cache if present
vep_cache = {}
if os.path.exists(cache_file):
    try:
        with open(cache_file, "r", encoding="utf-8") as f:
            vep_cache = json.load(f)
        print(f"Loaded {len(vep_cache)} existing cached annotations from {cache_file}.")
    except Exception as e:
        print(f"Error loading cache: {e}")

df = pd.read_parquet(parquet_file)
print(f"Loaded {len(df)} candidate variants from {parquet_file}.")

# Select variants requiring annotation:
# Balance across target_label (1 and 0), across Split 1 and Split 2
# Focus on variants with valid rs_id not yet in cache
pending = df[df["rs_id"].notna() & (~df["rs_id"].isin(vep_cache))]
print(f"Total variants with rs_id pending annotation: {len(pending)}")

# Take a balanced sample of 120 variants (60 Pathogenic, 60 Benign) across splits
sample_path = pending[pending["target_label"] == 1].head(60)
sample_benign = pending[pending["target_label"] == 0].head(60)
to_annotate = pd.concat([sample_path, sample_benign]).sample(frac=1, random_state=42)
print(f"Targeting {len(to_annotate)} variants for annotation in this run...")

def fetch_one(rs_id):
    url = f"https://rest.ensembl.org/vep/human/id/{rs_id}?content-type=application/json"
    headers = {"User-Agent": "GeneCopilotAI/1.0", "Content-Type": "application/json"}
    time.sleep(0.35)
    for attempt in range(1, 4):
        try:
            req = urllib.request.Request(url, headers=headers)
            with urllib.request.urlopen(req, timeout=15) as resp:
                data = json.loads(resp.read().decode("utf-8"))
                return (rs_id, True, data[0] if isinstance(data, list) and data else data)
        except urllib.error.HTTPError as e:
            if e.code in (429, 500, 503):
                time.sleep(1.5 * attempt)
            else:
                return (rs_id, False, str(e))
        except Exception as e:
            time.sleep(1.5 * attempt)
    return (rs_id, False, "Timeout after 3 attempts")

def extract_parsed(raw_vep, rs_id):
    msc = raw_vep.get("most_severe_consequence")
    tx_list = raw_vep.get("transcript_consequences", [])
    
    # Priority: canonical matching msc, or canonical, or matching msc
    sel_tx = None
    for tx in tx_list:
        if (tx.get("canonical") == 1 or tx.get("canonical") == "1") and msc in tx.get("consequence_terms", []):
            sel_tx = tx
            break
    if not sel_tx:
        for tx in tx_list:
            if tx.get("canonical") == 1 or tx.get("canonical") == "1":
                sel_tx = tx
                break
    if not sel_tx:
        for tx in tx_list:
            if msc in tx.get("consequence_terms", []):
                sel_tx = tx
                break
    if not sel_tx and tx_list:
        sel_tx = tx_list[0]
        
    primary_tx = sel_tx if sel_tx else {}
    
    # gnomAD frequencies
    gnomad_exome_af = None
    gnomad_genome_af = None
    colocated = raw_vep.get("colocated_variants", [])
    for cv in colocated:
        freqs = cv.get("frequencies", {})
        for allele, fdict in freqs.items():
            if isinstance(fdict, dict):
                gnomad_exome_af = fdict.get("gnomade", gnomad_exome_af)
                gnomad_genome_af = fdict.get("gnomadg", gnomad_genome_af)
                
    overall_af = gnomad_exome_af if gnomad_exome_af is not None else gnomad_genome_af
    
    # Severity mapping
    severity_map = {
        "transcript_ablation": 4, "splice_acceptor_variant": 4, "splice_donor_variant": 4,
        "stop_gained": 4, "frameshift_variant": 4, "stop_lost": 4, "start_lost": 4,
        "inframe_insertion": 3, "inframe_deletion": 3, "missense_variant": 3,
        "protein_altering_variant": 3, "splice_region_variant": 2, "synonymous_variant": 2,
        "stop_retained_variant": 2, "start_retained_variant": 2, "coding_sequence_variant": 2,
        "5_prime_UTR_variant": 1, "3_prime_UTR_variant": 1, "intron_variant": 1,
        "non_coding_transcript_exon_variant": 1, "upstream_gene_variant": 1, "downstream_gene_variant": 1
    }
    sev_rank = severity_map.get(msc, 1)
    
    return {
        "rs_id": rs_id,
        "assembly": raw_vep.get("assembly_name", "GRCh38"),
        "most_severe_consequence": msc,
        "consequence_severity_rank": sev_rank,
        "gene_symbol": primary_tx.get("gene_symbol"),
        "biotype": primary_tx.get("biotype"),
        "amino_acids": primary_tx.get("amino_acids"),
        "sift_prediction": primary_tx.get("sift_prediction"),
        "sift_score": primary_tx.get("sift_score"),
        "polyphen_prediction": primary_tx.get("polyphen_prediction"),
        "polyphen_score": primary_tx.get("polyphen_score"),
        "gnomad_af": overall_af,
        "gnomad_exomes_af": gnomad_exome_af,
        "gnomad_genomes_af": gnomad_genome_af,
        "is_frameshift": 1 if msc == "frameshift_variant" else 0
    }

# Execute concurrent fetch with 4 workers
t0 = time.time()
new_successes = 0
new_failures = 0

with ThreadPoolExecutor(max_workers=4) as executor:
    futures = {executor.submit(fetch_one, r): r for r in to_annotate["rs_id"]}
    for fut in as_completed(futures):
        rs_id, ok, data = fut.result()
        if ok:
            parsed = extract_parsed(data, rs_id)
            vep_cache[rs_id] = parsed
            new_successes += 1
        else:
            new_failures += 1
            print(f"Failed {rs_id}: {data}")

elapsed = time.time() - t0
print(f"Finished querying in {elapsed:.1f}s. New successes: {new_successes}, New failures: {new_failures}. Total cached: {len(vep_cache)}")

# Persist cache
os.makedirs(os.path.dirname(cache_file), exist_ok=True)
with open(cache_file, "w", encoding="utf-8") as f:
    json.dump(vep_cache, f, indent=2)
print(f"Saved cache to {cache_file}")

# Update dataframe with all cached annotations
print("Updating Parquet dataframe with cached annotations...")
for idx, row in df.iterrows():
    rs = row["rs_id"]
    if rs and rs in vep_cache:
        c = vep_cache[rs]
        df.at[idx, "consequence_severity"] = c.get("most_severe_consequence")
        df.at[idx, "sift_score"] = c.get("sift_score")
        df.at[idx, "polyphen_score"] = c.get("polyphen_score")
        df.at[idx, "gnomad_af"] = c.get("gnomad_af")
        df.at[idx, "gnomad_exomes_af"] = c.get("gnomad_exomes_af")
        df.at[idx, "gnomad_genomes_af"] = c.get("gnomad_genomes_af")
        df.at[idx, "annotation_status"] = "CACHED_VERIFIED"

# Save updated parquet
df.to_parquet(parquet_file, index=False, engine="pyarrow")
print(f"Updated {parquet_file} successfully! Total annotated rows: {(df['annotation_status'] == 'CACHED_VERIFIED').sum()}")
