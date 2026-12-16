import json

json_path = "data/analyses/run_56b0abac3fbd/clinvar_20261011_papu_prioritized.json"
with open(json_path, "r", encoding="utf-8") as f:
    data = json.load(f)

print("Metadata:", data.get("metadata"))
candidates = data.get("ranked_candidates", [])
print(f"Total candidates: {len(candidates)}")

target = "Y-630957-CGGCGGA-C"
found = [c for c in candidates if c.get("variant_id_norm") == target]
if found:
    print("\nTarget Candidate JSON:")
    print(json.dumps(found[0], indent=2))
else:
    print(f"Variant {target} not found!")
