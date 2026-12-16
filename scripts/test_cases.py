import pandas as pd, joblib
from sklearn.metrics import accuracy_score, roc_auc_score, confusion_matrix

df = pd.read_parquet('data/processed/clinvar/clinvar_training_candidates.parquet')
test_mask = df['split_gene_held_out'] == 'test'
y_test = df.loc[test_mask, 'target_label'].values
prep = joblib.load('models/preprocessor_gene_heldout.joblib')
model = joblib.load('models/xgboost_gene_heldout.joblib')

feat_cols = [
    'ref_len', 'alt_len', 'indel_length_delta', 'is_snv', 'gc_content_ref',
    'is_coding_frameshift', 'is_inframe_indel', 'clingen_is_definitive',
    'sift_score', 'polyphen_score', 'gnomad_af',
    'transition_transversion', 'variant_type', 'clingen_moi'
]

# Case A: from consequence_severity (15 ones)
dfA = df.copy()
dfA['is_coding_frameshift'] = (dfA['consequence_severity'] == 'frameshift_variant').astype(int)
dfA['is_inframe_indel'] = (dfA['consequence_severity'].isin(['inframe_deletion', 'inframe_insertion'])).astype(int)
X_test_A = prep.transform(dfA.loc[test_mask, feat_cols])
probs_A = model.predict_proba(X_test_A)[:, 1]
preds_A = (probs_A >= 0.5).astype(int)
print('Case A (consequence_severity) Accuracy:', accuracy_score(y_test, preds_A))
print('Case A (consequence_severity) ROC-AUC :', roc_auc_score(y_test, probs_A))
print('Case A Confusion Matrix:\n', confusion_matrix(y_test, preds_A))

# Case B: from is_frameshift_candidate
dfB = df.copy()
dfB['is_coding_frameshift'] = dfB['is_frameshift_candidate'].astype(int)
dfB['is_inframe_indel'] = ((dfB['variant_type'].isin(['Insertion', 'Deletion'])) & (dfB['indel_length_delta'] % 3 == 0)).astype(int)
X_test_B = prep.transform(dfB.loc[test_mask, feat_cols])
probs_B = model.predict_proba(X_test_B)[:, 1]
preds_B = (probs_B >= 0.5).astype(int)
print('\nCase B (is_frameshift_candidate) Accuracy:', accuracy_score(y_test, preds_B))
print('Case B (is_frameshift_candidate) ROC-AUC :', roc_auc_score(y_test, probs_B))
print('Case B Confusion Matrix:\n', confusion_matrix(y_test, preds_B))
