#!/usr/bin/env python3
"""
Test Ensembl VEP REST API POST batch endpoints
"""
import urllib.request
import urllib.error
import json
import time

test_rs_ids = ["rs1800562", "rs56116432", "rs267606829", "rs80359550", "rs113488022"]

print("=== Testing POST /vep/human/id ===")
url_id = "https://rest.ensembl.org/vep/human/id"
payload_id = json.dumps({"ids": test_rs_ids}).encode("utf-8")
headers = {
    "Content-Type": "application/json",
    "Accept": "application/json",
    "User-Agent": "GeneCopilotAI/1.0"
}

req_id = urllib.request.Request(url_id, data=payload_id, headers=headers, method="POST")
try:
    with urllib.request.urlopen(req_id, timeout=20) as resp:
        print(f"Status Code: {resp.status}")
        data = json.loads(resp.read().decode("utf-8"))
        print(f"Received {len(data)} results in response list.")
        for item in data[:3]:
            print(f"ID: {item.get('id')} | MSC: {item.get('most_severe_consequence')} | Colocated: {len(item.get('colocated_variants', []))}")
except Exception as e:
    print(f"POST /vep/human/id Error: {e}")

# Also test region POST endpoint with VCF format strings: "CHR START END REF/ALT STRAND" or "CHR START . REF ALT . . ."
print("\n=== Testing POST /vep/human/region ===")
test_regions = ["6 26092913 26092913 G/A 1", "9 133256042 133256042 C/T 1"]
url_reg = "https://rest.ensembl.org/vep/human/region"
payload_reg = json.dumps({"variants": test_regions}).encode("utf-8")
req_reg = urllib.request.Request(url_reg, data=payload_reg, headers=headers, method="POST")
try:
    with urllib.request.urlopen(req_reg, timeout=20) as resp:
        print(f"Status Code: {resp.status}")
        data_reg = json.loads(resp.read().decode("utf-8"))
        print(f"Received {len(data_reg)} results in response list.")
        for item in data_reg:
            print(f"Input: {item.get('input')} | MSC: {item.get('most_severe_consequence')}")
except Exception as e:
    print(f"POST /vep/human/region Error: {e}")
