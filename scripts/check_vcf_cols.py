import gzip

with gzip.open('data/raw/clinvar/variant_summary.txt.gz', 'rt', encoding='utf-8', errors='replace') as f:
    header = f.readline().strip().split('\t')
    cleaned_header = [c.lstrip('#') for c in header]
    col_idx = {c: i for i, c in enumerate(cleaned_header)}
    print('RefVCF idx:', col_idx.get('ReferenceAlleleVCF'), 'AltVCF idx:', col_idx.get('AlternateAlleleVCF'))
    for _ in range(5):
        row = f.readline().strip().split('\t')
        print('Name:', row[col_idx['Name']][:40], '| RefVCF:', row[col_idx['ReferenceAlleleVCF']], '| AltVCF:', row[col_idx['AlternateAlleleVCF']], '| PosVCF:', row[col_idx['PositionVCF']])
