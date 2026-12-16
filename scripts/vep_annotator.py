#!/usr/bin/env python3
"""
GeneCopilot AI - Ensembl VEP REST API Variant Annotation Script
---------------------------------------------------------------
Annotates genomic variants via the Ensembl VEP REST API (GRCh38).
Includes rate limiting, retries, exponential backoff, error handling,
logging, canonical transcript preference, and checkpointing.
"""

import os
import json
import time
import logging
import urllib.request
import urllib.error
from typing import List, Dict, Any, Optional

logging.basicConfig(level=logging.INFO, format="%(asctime)s [%(levelname)s] %(message)s")
logger = logging.getLogger("vep_annotator")

ENSEMBL_REST_BASE = "https://rest.ensembl.org"
RATE_LIMIT_DELAY = 0.35  # Polite delay (max ~3-5 req/sec)

def fetch_vep_annotation(variant_identifier: str, assembly: str = "GRCh38", max_retries: int = 4) -> Optional[Dict[str, Any]]:
    """
    Fetch VEP annotations for a variant identifier (rsID or HGVS) from Ensembl REST API.
    Uses exponential backoff for rate limits (429) or transient errors (500, 503).
    """
    url = f"{ENSEMBL_REST_BASE}/vep/human/id/{variant_identifier}?content-type=application/json"
    headers = {"Content-Type": "application/json", "User-Agent": "GeneCopilotAI/1.0"}
    
    for attempt in range(1, max_retries + 1):
        try:
            req = urllib.request.Request(url, headers=headers)
            time.sleep(RATE_LIMIT_DELAY)
            with urllib.request.urlopen(req, timeout=15) as response:
                if response.status == 200:
                    data = json.loads(response.read().decode("utf-8"))
                    return data[0] if isinstance(data, list) and len(data) > 0 else data
        except urllib.error.HTTPError as e:
            logger.warning(f"[{variant_identifier}] Attempt {attempt}/{max_retries} HTTP Error {e.code}: {e.reason}")
            if e.code in (429, 500, 503):
                wait_time = 2 ** attempt
                logger.info(f"[{variant_identifier}] Backing off for {wait_time}s...")
                time.sleep(wait_time)
            else:
                break
        except (urllib.error.URLError, TimeoutError) as e:
            logger.warning(f"[{variant_identifier}] Attempt {attempt}/{max_retries} Network Error: {e}")
            time.sleep(2 ** attempt)
        except Exception as e:
            logger.error(f"[{variant_identifier}] Unexpected error: {str(e)}")
            break
            
    return None

def extract_key_fields(vep_raw: Dict[str, Any]) -> Dict[str, Any]:
    """
    Extract structured fields: Gene/transcript IDs, consequences, variant type,
    protein change, SIFT/PolyPhen predictions, and gnomAD frequencies.
    Prefers canonical or protein-coding transcripts matching the most severe consequence.
    """
    msc = vep_raw.get("most_severe_consequence")
    tx_list = vep_raw.get("transcript_consequences", [])
    
    # Selection priority:
    # 1. Canonical transcript matching most severe consequence
    # 2. Any canonical transcript with protein change / SIFT
    # 3. Any transcript with consequence matching most severe consequence
    # 4. First transcript in list
    selected_tx = None
    for tx in tx_list:
        if (tx.get("canonical") == 1 or tx.get("canonical") == "1") and msc in tx.get("consequence_terms", []):
            selected_tx = tx
            break
            
    if not selected_tx:
        for tx in tx_list:
            if tx.get("canonical") == 1 or tx.get("canonical") == "1":
                selected_tx = tx
                break
                
    if not selected_tx:
        for tx in tx_list:
            if msc in tx.get("consequence_terms", []):
                selected_tx = tx
                break
                
    if not selected_tx and tx_list:
        selected_tx = tx_list[0]
        
    primary_tx = selected_tx if selected_tx else {}
    
    # Extract protein change
    aa = primary_tx.get("amino_acids")
    codons = primary_tx.get("codons")
    prot_start = primary_tx.get("protein_start")
    prot_change = None
    if aa:
        if "/" in aa:
            parts = aa.split("/")
            prot_change = f"p.{parts[0]}{prot_start}{parts[1]}" if prot_start else f"p.{aa}"
        else:
            prot_change = f"p.{aa}{prot_start}" if prot_start else f"p.{aa}"
            
    # Extract population frequencies from colocated_variants (gnomAD)
    gnomad_exome_af = None
    gnomad_genome_af = None
    pop_freqs = None
    colocated = vep_raw.get("colocated_variants", [])
    for cv in colocated:
        freqs = cv.get("frequencies", {})
        for allele, fdict in freqs.items():
            if isinstance(fdict, dict):
                gnomad_exome_af = fdict.get("gnomade", gnomad_exome_af)
                gnomad_genome_af = fdict.get("gnomadg", gnomad_genome_af)
                if not pop_freqs:
                    pop_freqs = {
                        "allele": allele,
                        "gnomad_exomes_af": fdict.get("gnomade"),
                        "gnomad_genomes_af": fdict.get("gnomadg"),
                        "afr": fdict.get("gnomade_afr", fdict.get("gnomadg_afr")),
                        "amr": fdict.get("gnomade_amr", fdict.get("gnomadg_amr")),
                        "eas": fdict.get("gnomade_eas", fdict.get("gnomadg_eas")),
                        "fin": fdict.get("gnomade_fin", fdict.get("gnomadg_fin")),
                        "nfe": fdict.get("gnomade_nfe", fdict.get("gnomadg_nfe")),
                        "sas": fdict.get("gnomade_sas", fdict.get("gnomadg_sas")),
                        "asj": fdict.get("gnomade_asj", fdict.get("gnomadg_asj"))
                    }

    # Best single gnomAD frequency
    overall_gnomad_af = gnomad_exome_af if gnomad_exome_af is not None else gnomad_genome_af

    return {
        "variant_id": vep_raw.get("id", vep_raw.get("input")),
        "assembly": vep_raw.get("assembly_name", "GRCh38"),
        "seq_region": vep_raw.get("seq_region_name"),
        "start": vep_raw.get("start"),
        "end": vep_raw.get("end"),
        "strand": vep_raw.get("strand"),
        "most_severe_consequence": msc,
        "variant_class": vep_raw.get("variant_class", primary_tx.get("biotype")),
        "gene_symbol": primary_tx.get("gene_symbol"),
        "gene_id": primary_tx.get("gene_id"),
        "transcript_id": primary_tx.get("transcript_id"),
        "hgnc_id": primary_tx.get("hgnc_id"),
        "biotype": primary_tx.get("biotype"),
        "protein_change": prot_change,
        "amino_acids": aa,
        "codons": codons,
        "sift_prediction": primary_tx.get("sift_prediction"),
        "sift_score": primary_tx.get("sift_score"),
        "polyphen_prediction": primary_tx.get("polyphen_prediction"),
        "polyphen_score": primary_tx.get("polyphen_score"),
        "gnomad_af": overall_gnomad_af,
        "gnomad_exomes_af": gnomad_exome_af,
        "gnomad_genomes_af": gnomad_genome_af,
        "population_frequencies": pop_freqs
    }

def batch_annotate(variants: List[str], output_path: str, checkpoint_interval: int = 5) -> Dict[str, Any]:
    """
    Annotate a batch of variants with logging, error tracking, and checkpointing.
    Returns metrics on success, failures, and coverage.
    """
    results = []
    failed = []
    os.makedirs(os.path.dirname(output_path), exist_ok=True)
    
    start_time = time.time()
    for idx, var in enumerate(variants, 1):
        logger.info(f"Annotating variant [{idx}/{len(variants)}]: {var}")
        raw = fetch_vep_annotation(var)
        if raw:
            parsed = extract_key_fields(raw)
            results.append(parsed)
            logger.info(f"-> SUCCESS {var}: Gene={parsed.get('gene_symbol')}, Consequence={parsed.get('most_severe_consequence')}, Protein={parsed.get('protein_change')}, gnomAD={parsed.get('gnomad_af')}")
        else:
            logger.warning(f"-> FAILED {var}: Could not retrieve VEP annotation after retries")
            failed.append(var)
            
        if idx % checkpoint_interval == 0 or idx == len(variants):
            with open(output_path, "w", encoding="utf-8") as f:
                json.dump(results, f, indent=2)
            logger.info(f"Checkpoint saved: {len(results)} records to {output_path}")

    elapsed = time.time() - start_time
    summary = {
        "total_requested": len(variants),
        "successful": len(results),
        "failed": len(failed),
        "failed_variants": failed,
        "duration_seconds": round(elapsed, 2),
        "output_file": output_path
    }
    return summary

if __name__ == "__main__":
    # Test on a representative panel of 8 ClinVar GRCh38 variants
    test_variants = [
        "rs1800562",    # HFE p.Cys282Tyr (Pathogenic missense)
        "rs267606829",  # FOXRED1 p.Gln232Ter (Pathogenic stop_gained)
        "rs56116432",   # ABO (Missense)
        "rs80359550",   # BRCA2 (Pathogenic frameshift)
        "rs121913527",  # KRAS p.Ala146Thr (Pathogenic missense)
        "rs113488022",  # BRAF p.Val600Glu (Pathogenic missense)
        "rs63750048",   # TP53 p.Arg273His (Pathogenic missense)
        "rs121912651"   # CFTR p.Gly551Asp (Pathogenic missense)
    ]
    out_file = "data/processed/annotations/vep_sample_annotation.json"
    res = batch_annotate(test_variants, out_file)
    print("\nAnnotation Execution Summary:")
    print(json.dumps(res, indent=2))
