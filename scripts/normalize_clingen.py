import csv

src_path = r"data/raw/clingen/gene_disease_validity.csv"
dst_path = r"data/processed/evidence/clingen_gene_disease_validity_normalized.csv"

rows = []
with open(src_path, "r", encoding="utf-8", errors="replace") as f:
    reader = csv.reader(f)
    for row in reader:
        if not row or len(row) < 7:
            continue
        # Check if line is header or separator
        if row[0].startswith("CLINGEN") or row[0].startswith("FILE") or row[0].startswith("WEBPAGE") or row[0].startswith("+++"):
            continue
        if row[0] == "GENE SYMBOL":
            continue
        gene_symbol = row[0].strip()
        hgnc_id = row[1].strip() if len(row) > 1 else ""
        disease_label = row[2].strip() if len(row) > 2 else ""
        mondo_id = row[3].strip() if len(row) > 3 else ""
        moi = row[4].strip() if len(row) > 4 else ""
        sop = row[5].strip() if len(row) > 5 else ""
        classification = row[6].strip() if len(row) > 6 else ""
        report_url = row[7].strip() if len(row) > 7 else ""
        cls_date = row[8].strip() if len(row) > 8 else ""
        gcep = row[9].strip() if len(row) > 9 else ""
        
        rows.append([
            gene_symbol, hgnc_id, disease_label, mondo_id,
            moi, sop, classification, report_url, cls_date, gcep
        ])

with open(dst_path, "w", newline="", encoding="utf-8") as f:
    writer = csv.writer(f)
    writer.writerow([
        "gene_symbol", "hgnc_id", "disease_label", "mondo_id",
        "mode_of_inheritance", "sop_version", "classification",
        "report_url", "classification_date", "gcep_expert_panel"
    ])
    writer.writerows(rows)

print(f"Normalized {len(rows)} ClinGen records into {dst_path}")
