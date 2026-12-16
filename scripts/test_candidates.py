#!/usr/bin/env python3
"""
Test additional candidate variants with retry logic
"""
import urllib.request
import urllib.error
import json
import time

variants = [
    "rs1800562",    # HFE C282Y (missense)
    "rs267606829",  # FOXRED1 Q232* (stop_gained)
    "rs56116432",   # ABO (missense)
    "rs80359550",   # BRCA2 (frameshift)
    "rs121913527",  # KRAS A146T (missense)
    "rs113488022",  # BRAF V600E (missense)
    "rs63750048",   # TP53 R273H (missense)
    "rs121912651",  # CFTR G551D (missense)
    "rs28897743",   # BRCA1 5382insC (frameshift)
    "rs267606830"   # FOXRED1 N430S (retry)
]

def query_with_retry(v, max_retries=3):
    url = f"https://rest.ensembl.org/vep/human/id/{v}?content-type=application/json"
    headers = {"User-Agent": "GeneCopilotAI/1.0", "Content-Type": "application/json"}
    for attempt in range(1, max_retries + 1):
        try:
            time.sleep(0.3)
            req = urllib.request.Request(url, headers=headers)
            with urllib.request.urlopen(req, timeout=12) as resp:
                data = json.loads(resp.read().decode("utf-8"))
                return data[0] if isinstance(data, list) else data
        except (urllib.error.HTTPError, urllib.error.URLError, TimeoutError) as e:
            print(f"[{v}] Attempt {attempt} failed: {e}")
            time.sleep(1.5 * attempt)
        except Exception as e:
            print(f"[{v}] Unexpected error: {e}")
            break
    return None

results = {}
for v in variants:
    data = query_with_retry(v)
    if data:
        results[v] = {
            "assembly": data.get("assembly_name"),
            "msc": data.get("most_severe_consequence"),
            "tx_count": len(data.get("transcript_consequences", [])),
            "colocated_count": len(data.get("colocated_variants", []))
        }
        print(f"SUCCESS: {v} -> Assembly: {data.get('assembly_name')}, MSC: {data.get('most_severe_consequence')}")
    else:
        print(f"FAILED: {v}")

print(f"\nTotal success: {len(results)}/{len(variants)}")
