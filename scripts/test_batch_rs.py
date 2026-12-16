#!/usr/bin/env python3
"""
Test POST /vep/human/id with batch size 20
"""
import pandas as pd
import urllib.request
import urllib.error
import json
import time

df = pd.read_parquet("data/processed/clinvar/clinvar_training_candidates.parquet")
rs_subset = df[df["rs_id"].notna()]["rs_id"].head(20).tolist()
print(f"Testing batch of {len(rs_subset)} rsIDs: {rs_subset[:5]}...")

url = "https://rest.ensembl.org/vep/human/id"
payload = json.dumps({"ids": rs_subset}).encode("utf-8")
headers = {
    "Content-Type": "application/json",
    "Accept": "application/json",
    "User-Agent": "GeneCopilotAI/1.0"
}

t0 = time.time()
req = urllib.request.Request(url, data=payload, headers=headers, method="POST")
try:
    with urllib.request.urlopen(req, timeout=20) as resp:
        elapsed = time.time() - t0
        data = json.loads(resp.read().decode("utf-8"))
        print(f"Batch completed in {elapsed:.2f} seconds! HTTP {resp.status}. Received {len(data)} results.")
        annotated_ids = set([x.get("id") for x in data if "id" in x])
        print(f"Annotated unique IDs: {len(annotated_ids)} / {len(rs_subset)}")
except Exception as e:
    print("Batch POST error:", e)
