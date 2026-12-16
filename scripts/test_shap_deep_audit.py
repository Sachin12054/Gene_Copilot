import joblib
import json
import shap
import numpy as np
import pandas as pd

prep = joblib.load('models/preprocessor_gene_heldout.joblib')
xgb = joblib.load('models/xgboost_gene_heldout.joblib')
feat_names = prep.get_feature_names_out().tolist()
explainer = shap.TreeExplainer(xgb)

with open("data/processed/inference/sample_patient_grch38_prioritized.json") as f:
    data = json.load(f)

print("="*75)
print("SHAP DEEP INTEGRITY AUDIT ACROSS ALL VARIANT TYPES")
print("="*75)

for i, cand in enumerate(data["ranked_candidates"]):
    row_df = pd.DataFrame([cand])[prep.transformers[0][2] + prep.transformers[1][2]]
    X_trans = prep.transform(row_df)
    shap_vals = explainer.shap_values(X_trans)[0]
    base_val = explainer.expected_value
    sum_val = base_val + np.sum(shap_vals)
    prob_from_shap = 1.0 / (1.0 + np.exp(-sum_val))
    prob_xgb = xgb.predict_proba(X_trans)[:, 1][0]
    
    print(f"\nCandidate #{cand['priority_rank']}: {cand['variant_id_norm']} ({cand['gene_symbol']})")
    print(f"  Type: {cand['variant_type']} | is_snv: {cand['is_snv']} | Consequence: {cand['consequence']}")
    print(f"  Base value (E[f(x)]): {base_val:.4f} | Sum of SHAP: {np.sum(shap_vals):+.4f} | Total log-odds: {sum_val:+.4f}")
    print(f"  Sigmoid(log-odds): {prob_from_shap:.4f} | Model predict_proba: {prob_xgb:.4f} | Diff: {abs(prob_from_shap - prob_xgb):.6f}")
    assert abs(prob_from_shap - prob_xgb) < 1e-4, "SHAP additivity mismatch!"
    
    # Top 3 features by absolute SHAP impact
    top_idx = np.argsort(np.abs(shap_vals))[::-1][:3]
    print("  Top 3 SHAP Drivers:")
    for idx in top_idx:
        fn = feat_names[idx]
        sv = shap_vals[idx]
        raw_val = X_trans[0][idx]
        print(f"    - {fn} = {raw_val} -> SHAP: {sv:+.4f} ({'Increases Model Score' if sv > 0 else 'Decreases Model Score'})")
