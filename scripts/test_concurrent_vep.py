#!/usr/bin/env python3
"""
Test concurrent multi-threaded VEP GET querying with rate limiting
"""
import urllib.request
import urllib.error
import json
import time
from concurrent.futures import ThreadPoolExecutor, as_completed
import pandas as pd

df = pd.read_parquet("data/processed/clinvar/clinvar_training_candidates.parquet")
test_rs = df[df["rs_id"].notna()]["rs_id"].head(25).tolist()

print(f"Testing 5-worker concurrent querying on {len(test_rs)} variants...")

def query_one(rs_id):
    url = f"https://rest.ensembl.org/vep/human/id/{rs_id}?content-type=application/json"
    headers = {"User-Agent": "GeneCopilotAI/1.0", "Content-Type": "application/json"}
    time.sleep(0.3)
    try:
        req = urllib.request.Request(url, headers=headers)
        with urllib.request.urlopen(req, timeout=12) as resp:
            data = json.loads(resp.read().decode("utf-8"))
            entry = data[0] if isinstance(data, list) else data
            return (rs_id, True, entry.get("most_severe_consequence"))
    except Exception as e:
        return (rs_id, False, str(e))

t0 = time.time()
results = []
with ThreadPoolExecutor(max_workers=4) as executor:
    futures = [executor.submit(query_one, r) for r in test_rs]
    for fut in as_completed(futures):
        results.append(fut.result())

elapsed = time.time() - t0
successes = sum(1 for r in results if r[1])
print(f"Completed {len(results)} queries in {elapsed:.2f}s ({len(results)/elapsed:.1f} var/sec)!")
print(f"Successes: {successes} / {len(results)}")
for r in results[:5]:
    print(" ", r)
