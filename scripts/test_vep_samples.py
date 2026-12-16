#!/usr/bin/env python3
"""
Test VEP API queries on ClinVar GRCh38 sample variants
"""
import urllib.request
import json
import time

variants = [
    {"rs": "rs1800562", "gene": "HFE", "expected": "missense_variant (p.Cys282Tyr)"},
    {"rs": "rs267606829", "gene": "FOXRED1", "expected": "stop_gained (p.Gln232Ter)"},
    {"rs": "rs267606830", "gene": "FOXRED1", "expected": "missense_variant (p.Asn430Ser)"},
    {"rs": "rs56116432", "gene": "ABO", "expected": "missense_variant"},
    {"rs": "rs80359550", "gene": "BRCA2", "expected": "frameshift_variant (c.2808_2811del)"},
    {"rs": "rs121913527", "gene": "TP53", "expected": "missense_variant (p.Arg248Gln)"},
    {"rs": "rs1048943", "gene": "APOE", "expected": "missense_variant (p.Cys130Arg)"},
    {"rs": "rs11549407", "gene": "HFE", "expected": "missense_variant (p.Ser65Cys)"}
]

print("Querying Ensembl VEP REST API for sample ClinVar variants (GRCh38)...")
for item in variants:
    v = item["rs"]
    url = f"https://rest.ensembl.org/vep/human/id/{v}?content-type=application/json"
    req = urllib.request.Request(url, headers={"User-Agent": "GeneCopilotAI/1.0", "Content-Type": "application/json"})
    try:
        time.sleep(0.25)
        with urllib.request.urlopen(req, timeout=15) as resp:
            data = json.loads(resp.read().decode("utf-8"))
            entry = data[0] if isinstance(data, list) else data
            asm = entry.get("assembly_name")
            msc = entry.get("most_severe_consequence")
            txs = entry.get("transcript_consequences", [])
            colocated = entry.get("colocated_variants", [])
            
            # Find primary/canonical transcript or one with consequence matching msc
            chosen_tx = None
            for tx in txs:
                if tx.get("canonical") == 1 or tx.get("canonical") == "1":
                    chosen_tx = tx
                    break
            if not chosen_tx:
                for tx in txs:
                    if msc in tx.get("consequence_terms", []):
                        chosen_tx = tx
                        break
            if not chosen_tx and txs:
                chosen_tx = txs[0]
                
            # Check gnomad af
            gnomad_af = None
            for cv in colocated:
                freqs = cv.get("frequencies", {})
                for allele, fdict in freqs.items():
                    if isinstance(fdict, dict):
                        af = fdict.get("gnomade", fdict.get("gnomadg"))
                        if af is not None:
                            gnomad_af = af
                            break
                            
            gene_sym = chosen_tx.get("gene_symbol") if chosen_tx else None
            aa = chosen_tx.get("amino_acids") if chosen_tx else None
            prot_change = f"p.{aa}" if aa else None
            sift = chosen_tx.get("sift_prediction") if chosen_tx else None
            polyphen = chosen_tx.get("polyphen_prediction") if chosen_tx else None
            
            print(f"[{v}] Asm: {asm} | Gene: {gene_sym} | MSC: {msc} | Prot: {prot_change} | SIFT: {sift} | PolyPhen: {polyphen} | gnomAD AF: {gnomad_af}")
    except Exception as e:
        print(f"[{v}] ERROR: {e}")
