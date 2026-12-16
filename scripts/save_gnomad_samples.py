import json

with open("data/processed/annotations/vep_sample_annotation.json", "r", encoding="utf-8") as f:
    annotations = json.load(f)

gnomad_list = []
for item in annotations:
    gnomad_list.append({
        "variant_id": item.get("variant_id"),
        "gene_symbol": item.get("gene_symbol"),
        "chrom": item.get("seq_region"),
        "pos": item.get("start"),
        "assembly": item.get("assembly"),
        "consequence": item.get("most_severe_consequence"),
        "gnomad_af": item.get("gnomad_af"),
        "gnomad_exomes_af": item.get("gnomad_exomes_af"),
        "gnomad_genomes_af": item.get("gnomad_genomes_af"),
        "population_frequencies": item.get("population_frequencies")
    })

with open("data/processed/annotations/gnomad_sample_frequencies.json", "w", encoding="utf-8") as f:
    json.dump(gnomad_list, f, indent=2)

print(f"Saved {len(gnomad_list)} gnomAD frequency records to data/processed/annotations/gnomad_sample_frequencies.json")
