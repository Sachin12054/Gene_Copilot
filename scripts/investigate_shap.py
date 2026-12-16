import joblib
import json
import shap
import numpy as np
import pandas as pd

prep = joblib.load('models/preprocessor_gene_heldout.joblib')
xgb = joblib.load('models/xgboost_gene_heldout.joblib')

print("=== TRANSFORMER DETAILS ===")
for name, transformer, cols in prep.transformers:
    print(f"Transformer {name} -> {cols}")

feat_names = prep.get_feature_names_out().tolist()
print(f"\nTotal transformed feature names ({len(feat_names)}):")
for i, f in enumerate(feat_names):
    print(f"  [{i}] {f}")

# Check sample patient inference
df_inf = pd.read_csv("data/processed/inference/sample_patient_grch38_prioritized.csv")
print("\nFirst row of prioritized CSV:")
print(df_inf.iloc[0].to_dict())

with open("data/processed/inference/sample_patient_grch38_prioritized.json") as f:
    inf_json = json.load(f)

first_var = inf_json["ranked_candidates"][0]
print("\nFirst candidate in JSON:")
print(f"Variant: {first_var['variant_id_norm']}, Gene: {first_var['gene_symbol']}")
print(f"is_snv: {first_var['is_snv']}, consequence: {first_var['consequence']}")
print(f"ref_len: {first_var['ref_len']}, alt_len: {first_var['alt_len']}")
print(f"Top SHAP features: {first_var['top_shap_features']}")

# Let's recreate the exact transformed vector for row 1
input_cols = prep.transformers[0][2] + prep.transformers[1][2]
row_df = pd.DataFrame([first_var])[input_cols]
print("\nRaw input DataFrame for row 1:")
print(row_df)

transformed = prep.transform(row_df)
print("\nTransformed vector shape:", transformed.shape)
for i, (fn, val) in enumerate(zip(feat_names, transformed[0])):
    print(f"  [{i}] {fn}: {val}")

# Run TreeExplainer
explainer = shap.TreeExplainer(xgb)
shap_values = explainer.shap_values(transformed)
expected_value = explainer.expected_value
print(f"\nBase value (expected_value): {expected_value}")
print(f"SHAP values for row 1:")
sum_shap = expected_value + np.sum(shap_values[0])
print(f"Sum of (base + shap): {sum_shap}")
prob_from_logodds = 1.0 / (1.0 + np.exp(-sum_shap))
print(f"Logistic sigmoid of (base + shap): {prob_from_logodds}")
prob_xgb = xgb.predict_proba(transformed)[:, 1][0]
print(f"xgb.predict_proba: {prob_xgb}")

print("\nAll SHAP values for row 1:")
for i, (fn, sv) in enumerate(zip(feat_names, shap_values[0])):
    print(f"  [{i}] {fn}: shap={sv:+.4f} (raw={transformed[0][i]})")
