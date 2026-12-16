#!/usr/bin/env python3
"""
Test batch POST performance on 100 variants from clinvar_training_candidates.parquet
"""
import pandas as pd
import urllib.request
import urllib.error
import json
import time

df = pd.read_parquet("data/processed/clinvar/clinvar_training_candidates.parquet")
print(f"Loaded {len(df)} candidate variants.")

# Select first 100 variants
sample_100 = df.head(100)

# Build VCF region lines: "CHR START END REF/ALT 1"
# For deletions / insertions:
# If ref='GGAT', alt='T' -> start=pos, end=pos+len(ref)-1, allele_string='GGAT/T'
variants_input = []
variant_map = {} # input_str -> variant_id_norm

for idx, row in sample_100.iterrows():
    chrom = str(row["chrom"])
    pos = int(row["pos"])
    ref = str(row["ref"])
    alt = str(row["alt"])
    end = pos + len(ref) - 1
    input_str = f"{chrom} {pos} {end} {ref}/{alt} 1"
    variants_input.append(input_str)
    variant_map[input_str] = row["variant_id_norm"]

print(f"Testing batch of {len(variants_input)} variants on POST /vep/human/region...")

url = "https://rest.ensembl.org/vep/human/region"
payload = json.dumps({"variants": variants_input}).encode("utf-8")
headers = {
    "Content-Type": "application/json",
    "Accept": "application/json",
    "User-Agent": "GeneCopilotAI/1.0"
}

t0 = time.time()
req = urllib.request.Request(url, data=payload, headers=headers, method="POST")
try:
    with urllib.request.urlopen(req, timeout=30) as resp:
        elapsed = time.time() - t0
        data = json.loads(resp.read().decode("utf-8"))
        print(f"Batch completed in {elapsed:.2f} seconds! HTTP {resp.status}. Received {len(data)} results.")
        # Check first 3 results
        for item in data[:3]:
            print("Item input:", item.get("input"), "| MSC:", item.get("most_severe_consequence"))
except Exception as e:
    print("Batch POST error:", e)
