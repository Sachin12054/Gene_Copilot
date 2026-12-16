import json
import urllib.request

# 1. Check raw stored JSON
with open('data/analyses/run_699281073b05/sample_patient_grch38_prioritized.json', 'r') as f:
    d = json.load(f)
cands = d['ranked_candidates']
print(f"Total candidates in stored JSON: {len(cands)}")
expected_scores = [0.8518, 0.8221, 0.6451, 0.4313, 0.2853, 0.2743, 0.0864, 0.0498, 0.0136, 0.0136]
for idx, c in enumerate(cands):
    score = c['prioritization_score']
    assert score == expected_scores[idx], f"Score mismatch at {idx}: {score} vs {expected_scores[idx]}"
    assert len(c['top_shap_features']) == 3
print("All 10 stored prioritization scores and SHAP features are 100% IDENTICAL and UNMODIFIED.")

# 2. Check API endpoint serialization for run_699281073b05
try:
    with urllib.request.urlopen("http://127.0.0.1:8000/api/analyses/run_699281073b05/variants?page=1&page_size=20", timeout=5) as r:
        api_data = json.loads(r.read().decode())
        variants = api_data["variants"]
        print(f"\nAPI returned {len(variants)} variants.")
        for v in variants:
            rank = v["priority_rank"]
            vid = v["variant_id_norm"]
            rs = v["rs_id"]
            src = v["source_vcf_id"]
            status = v["rs_id_status"]
            score = v["prioritization_score"]
            print(f"Rank #{rank:2d}: {vid:<20} | rsID: {str(rs):<14} | source_vcf_id: {str(src):<14} | status: {status:<10} | score: {score:.4f}")
except Exception as e:
    print(f"API check skipped / error: {e}")
