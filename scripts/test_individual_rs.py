#!/usr/bin/env python3
import urllib.request
import json

rs_list = ['rs2146291027', 'rs886040024', 'rs563419094', 'rs112910027', 'rs199612265']
for r in rs_list:
    url = f"https://rest.ensembl.org/vep/human/id/{r}?content-type=application/json"
    req = urllib.request.Request(url, headers={"User-Agent": "GeneCopilotAI/1.0"})
    try:
        with urllib.request.urlopen(req, timeout=10) as resp:
            data = json.loads(resp.read().decode("utf-8"))
            print(f"{r}: SUCCESS ({len(data)} results)")
    except Exception as e:
        print(f"{r}: FAILED ({e})")
