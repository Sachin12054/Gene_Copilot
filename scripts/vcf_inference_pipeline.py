#!/usr/bin/env python3
"""
GeneCopilot AI - VCF Inference & Variant Prioritization Pipeline
-----------------------------------------------------------------
Accepts an input VCF file (GRCh38), validates format and assembly,
normalizes variants, queries VEP annotations (cache + polite API fallback),
constructs exact preprocessor features, applies the champion XGBoost model,
computes per-variant SHAP feature attributions, and outputs ranked candidates.

Clinical Disclaimer:
Model outputs are mathematical variant prioritization scores (0.0 to 1.0),
NOT clinical diagnostic probabilities or proof of causality.
"""

import os
import sys
import re
import json
import time
import gzip
import argparse
import logging
import joblib
import math
import numpy as np
import pandas as pd
import shap
import urllib.request
import urllib.error

logging.basicConfig(level=logging.INFO, format="%(asctime)s [%(levelname)s] %(message)s")
logger = logging.getLogger("vcf_inference")

try:
    from backend.app.services.rsid_verification_service import RsidVerificationService
except ImportError:
    sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))
    from backend.app.services.rsid_verification_service import RsidVerificationService

CLINGEN_CSV = "data/processed/evidence/clingen_gene_disease_validity_normalized.csv"
VEP_CACHE_JSON = "data/processed/annotations/vep_cache.json"
MODEL_PATH = "models/xgboost_gene_heldout.joblib"
PREPROCESSOR_PATH = "models/preprocessor_gene_heldout.joblib"

EXPECTED_NUM_COLS = [
    "ref_len", "alt_len", "indel_length_delta", "is_snv", "gc_content_ref",
    "is_coding_frameshift", "is_inframe_indel", "clingen_is_definitive",
    "sift_score", "polyphen_score", "gnomad_af"
]
EXPECTED_CAT_COLS = [
    "transition_transversion", "variant_type", "clingen_moi"
]

def calc_transition_transversion(ref: str, alt: str) -> str:
    if len(ref) != 1 or len(alt) != 1:
        return "NON_SNV"
    pair = (ref.upper(), alt.upper())
    transitions = {("A", "G"), ("G", "A"), ("C", "T"), ("T", "C")}
    if pair in transitions:
        return "TRANSITION"
    bases = {"A", "C", "G", "T"}
    if pair[0] in bases and pair[1] in bases:
        return "TRANSVERSION"
    return "OTHER"

def determine_variant_type(ref: str, alt: str) -> str:
    if len(ref) == 1 and len(alt) == 1:
        return "single nucleotide variant"
    elif len(alt) < len(ref):
        return "Deletion"
    elif len(alt) > len(ref):
        return "Insertion"
    else:
        return "Indel"

CONSEQUENCE_SEVERITY_ORDER = [
    "frameshift_variant",
    "splice_acceptor_variant",
    "splice_donor_variant",
    "stop_gained",
    "stop_lost",
    "start_lost",
    "initiator_codon_variant",
    "inframe_insertion",
    "inframe_deletion",
    "missense_variant",
    "protein_altering_variant",
    "splice_region_variant",
    "synonymous_variant",
    "5_prime_UTR_variant",
    "3_prime_UTR_variant",
    "intron_variant",
    "non_coding_transcript_exon_variant",
    "non_coding_transcript_variant",
    "intergenic_variant",
    "upstream_gene_variant",
    "downstream_gene_variant",
]

def extract_consequence_from_mc(mc_str: str = None) -> str | None:
    if not mc_str:
        return None
    raw_terms = []
    for item in str(mc_str).split(","):
        token = item.strip()
        if "|" in token:
            c = token.split("|")[-1].strip()
        else:
            c = token
        if c.lower() == "nonsense":
            c = "stop_gained"
        if c:
            raw_terms.append(c)
    if not raw_terms:
        return None
    
    def severity_rank(term: str) -> int:
        try:
            return CONSEQUENCE_SEVERITY_ORDER.index(term)
        except ValueError:
            return 999
            
    raw_terms.sort(key=severity_rank)
    return raw_terms[0]

def extract_clinvar_stars(revstat: str = None) -> int:
    if not revstat:
        return 0
    r = str(revstat).lower()
    if "practice_guideline" in r:
        return 4
    if "reviewed_by_expert_panel" in r:
        return 3
    if "multiple_submitters" in r and "no_conflicts" in r:
        return 2
    if "no_assertion" in r:
        return 0
    if "single_submitter" in r or "criteria_provided" in r:
        return 1
    return 0

def validate_vcf_header(vcf_path: str, user_assembly: str = "GRCh38") -> dict:
    """
    Validate that file exists, has ##fileformat=VCF, and checks reference assembly.
    Rejects incompatible assemblies (e.g. GRCh37/hg19).
    Supports both plaintext .vcf and gzipped .vcf.gz files.
    Detects whether the input is an authoritative ClinVar catalogue or a patient exome cohort.
    """
    if not os.path.exists(vcf_path):
        raise FileNotFoundError(f"VCF file not found: {vcf_path}")
        
    has_fileformat = False
    detected_assembly = None
    header_lines = []
    is_clinvar_source = False
    has_sample_columns = False
    
    open_fn = gzip.open if vcf_path.endswith(".gz") else open
    with open_fn(vcf_path, "rt", encoding="utf-8", errors="replace") as f:
        for line in f:
            if line.startswith("##fileformat=VCF"):
                has_fileformat = True
            if line.startswith("##"):
                header_lines.append(line.strip())
                lower = line.lower()
                if "source=clinvar" in lower or 'source="clinvar"' in lower:
                    is_clinvar_source = True
                if "grch38" in lower or "hg38" in lower:
                    detected_assembly = "GRCh38"
                elif "grch37" in lower or "hg19" in lower or "b37" in lower:
                    detected_assembly = "GRCh37"
            elif line.startswith("#CHROM"):
                cols = line.strip().split("\t")
                if len(cols) > 8:
                    has_sample_columns = True
                break
                
    if not has_fileformat:
        raise ValueError(f"Invalid VCF: {vcf_path} does not start with ##fileformat=VCF header.")
        
    if detected_assembly == "GRCh37":
        raise ValueError(
            f"Incompatible Reference Assembly: VCF header indicates '{detected_assembly}'. "
            "GeneCopilot AI models are trained strictly on GRCh38. "
            "Please liftover your variants to GRCh38 before running inference."
        )
        
    effective_assembly = detected_assembly if detected_assembly else user_assembly
    
    has_clinvar_header = any("clinvar" in h.lower() or "clnsig" in h.lower() for h in header_lines)
    if is_clinvar_source or (not has_sample_columns and has_clinvar_header):
        cohort_type = "clinvar_catalogue"
    else:
        cohort_type = "patient_cohort"
        
    logger.info(f"VCF Validation passed. Effective reference assembly: {effective_assembly}, Cohort Type: {cohort_type}")
    return {
        "effective_assembly": effective_assembly,
        "header_count": len(header_lines),
        "cohort_type": cohort_type,
        "is_clinvar_catalogue": (cohort_type == "clinvar_catalogue")
    }

def parse_vcf_records(vcf_path: str, max_decompressed_bytes: int = None) -> pd.DataFrame:
    """
    Parses VCF data records, splitting multi-allelic ALT alleles into separate rows.
    Supports both plaintext .vcf and gzipped .vcf.gz files.
    """
    records = []
    open_fn = gzip.open if vcf_path.endswith(".gz") else open
    bytes_read = 0
    with open_fn(vcf_path, "rt", encoding="utf-8", errors="replace") as f:
        for line in f:
            if max_decompressed_bytes is not None:
                bytes_read += len(line.encode("utf-8"))
                if bytes_read > max_decompressed_bytes:
                    raise ValueError(
                        f"Decompressed stream exceeds maximum permitted limit of {max_decompressed_bytes // (1024*1024)} MiB."
                    )
            if line.startswith("#"):
                continue
            parts = line.strip().split("\t")
            if len(parts) < 5:
                continue
                
            chrom = parts[0].replace("chr", "").replace("CHR", "")
            pos = int(parts[1])
            vid = parts[2] if parts[2] != "." else None
            ref = parts[3].upper()
            alts = parts[4].upper().split(",")
            qual = parts[5] if len(parts) > 5 else "."
            filter_status = parts[6] if len(parts) > 6 else "."
            info = parts[7] if len(parts) > 7 else ""
            
            # Extract info keys
            info_dict = {}
            for item in info.split(";"):
                if "=" in item:
                    k, v = item.split("=", 1)
                    info_dict[k] = v
                else:
                    info_dict[item] = True
                    
            # Validate nucleotide characters
            valid_bases = set("ACGTN")
            if not set(ref).issubset(valid_bases):
                logger.warning(f"Invalid reference allele '{ref}' at chr{chrom}:{pos}. Expected A,C,G,T,N.")
                
            # Extract gene symbol hint (checking GENE, SYMBOL, and ClinVar GENEINFO)
            gene_hint = info_dict.get("GENE") or info_dict.get("SYMBOL")
            if not gene_hint and "GENEINFO" in info_dict:
                gi = str(info_dict["GENEINFO"]).strip()
                if gi:
                    gene_hint = gi.split(":")[0].split("|")[0].strip()

            # Extract consequence from MC tag if available
            source_consequence = extract_consequence_from_mc(info_dict.get("MC"))

            # Extract rsID and ClinVar Variation ID
            # In ClinVar VCFs, column 3 (vid) is the ClinVar Variation ID (numeric)
            # dbSNP rsID is stored in INFO RS=...
            candidate_rs = None
            clinvar_variation_id = None
            source_vcf_id = None
            
            if vid and str(vid).strip() not in (".", "nan", "None", ""):
                source_vcf_id = str(vid).strip()
                if source_vcf_id.lower().startswith("rs"):
                    candidate_rs = source_vcf_id
                else:
                    clinvar_variation_id = source_vcf_id

            if "RS" in info_dict and str(info_dict["RS"]).strip() not in (".", "nan", "None", ""):
                raw_rs = str(info_dict["RS"]).strip().split("|")[0].split(",")[0].strip()
                if raw_rs:
                    if not raw_rs.lower().startswith("rs"):
                        candidate_rs = f"rs{raw_rs}"
                    else:
                        candidate_rs = raw_rs

            # ClinVar Curated Clinical Significance & Review Status
            raw_clnsig = info_dict.get("CLNSIG")
            clinvar_clnsig = None
            if raw_clnsig and str(raw_clnsig).strip() not in (".", "nan", "None", ""):
                clinvar_clnsig = str(raw_clnsig).replace("_", " ")

            clinvar_revstat = info_dict.get("CLNREVSTAT")
            if clinvar_revstat and str(clinvar_revstat).strip() in (".", "nan", "None", ""):
                clinvar_revstat = None
            clinvar_stars = extract_clinvar_stars(clinvar_revstat)

            clinvar_disease_names = None
            raw_clndn = info_dict.get("CLNDN")
            if raw_clndn and str(raw_clndn).strip() not in (".", "nan", "None", ""):
                clinvar_disease_names = str(raw_clndn).replace("_", " ").replace("|", " | ")

            clinvar_allele_id = info_dict.get("ALLELEID")
            if clinvar_allele_id and str(clinvar_allele_id).strip() in (".", "nan", "None", ""):
                clinvar_allele_id = None

            for alt in alts:
                if not set(alt).issubset(valid_bases):
                    logger.warning(f"Invalid alternate allele '{alt}' at chr{chrom}:{pos}. Expected A,C,G,T,N.")
                variant_id_norm = f"{chrom}-{pos}-{ref}-{alt}"
                records.append({
                    "chrom": chrom,
                    "pos": pos,
                    "id": vid,
                    "source_vcf_id": source_vcf_id,
                    "clinvar_variation_id": clinvar_variation_id,
                    "clinvar_allele_id": clinvar_allele_id,
                    "rs_id": candidate_rs,
                    "ref": ref,
                    "alt": alt,
                    "qual": qual,
                    "filter": filter_status,
                    "variant_id_norm": variant_id_norm,
                    "gene_hint": gene_hint,
                    "source_consequence": source_consequence,
                    "clinvar_clnsig": clinvar_clnsig,
                    "clinvar_review_status": clinvar_revstat,
                    "clinvar_stars": clinvar_stars,
                    "clinvar_disease_names": clinvar_disease_names,
                    "info_raw": info
                })
                
    # Run allele-specific rsID verification after multiallelic decomposition
    records = RsidVerificationService.verify_biallelic_records(records, assembly="GRCh38")
    df = pd.DataFrame(records)
    logger.info(f"Parsed and verified {len(df)} variants from {vcf_path}.")
    return df

def fetch_live_vep(rs_id: str) -> dict:
    """Polite single-variant VEP fetcher for uncached rsIDs."""
    url = f"https://rest.ensembl.org/vep/human/id/{rs_id}?content-type=application/json"
    headers = {"User-Agent": "GeneCopilotAI/1.0", "Content-Type": "application/json"}
    try:
        time.sleep(0.35)
        req = urllib.request.Request(url, headers=headers)
        with urllib.request.urlopen(req, timeout=10) as resp:
            data = json.loads(resp.read().decode("utf-8"))
            if isinstance(data, list) and len(data) > 0:
                raw = data[0]
                msc = raw.get("most_severe_consequence")
                tx_list = raw.get("transcript_consequences", [])
                sel_tx = tx_list[0] if tx_list else {}
                return {
                    "rs_id": rs_id,
                    "most_severe_consequence": msc,
                    "gene_symbol": sel_tx.get("gene_symbol"),
                    "sift_score": sel_tx.get("sift_score"),
                    "polyphen_score": sel_tx.get("polyphen_score"),
                    "gnomad_af": None
                }
    except Exception as e:
        logger.warning(f"Live VEP query failed for {rs_id}: {e}")
    return {}

def annotate_and_build_features(
    df: pd.DataFrame,
    vep_cache: dict,
    clingen_lookup: dict,
    cohort_type: str = "patient_cohort"
) -> pd.DataFrame:
    """
    Constructs the exact 14 features required by the preprocessor.
    Preserves missing annotations as np.nan without zero-imputation.
    Carries forward ClinVar curated assertions and source consequences.
    """
    records = []
    
    for _, row in df.iterrows():
        ref = row["ref"]
        alt = row["alt"]
        rs_id = row.get("rs_id")
        source_vcf_id = row.get("source_vcf_id")
        rs_id_status = row.get("rs_id_status", "unverified" if (rs_id or source_vcf_id) else "novel")
        rs_id_details = row.get("rs_id_details", "")
        if pd.isna(rs_id) or str(rs_id).lower() in ["nan", "none", ".", ""]:
            rs_id = None
        if pd.isna(source_vcf_id) or str(source_vcf_id).lower() in ["nan", "none", ".", ""]:
            source_vcf_id = None
        vid = row["variant_id_norm"]
        
        # 1. Sequence features
        ref_len = len(ref)
        alt_len = len(alt)
        indel_length_delta = alt_len - ref_len
        is_snv = 1 if (ref_len == 1 and alt_len == 1) else 0
        gc_content_ref = round((ref.count("G") + ref.count("C")) / len(ref), 4)
        transition_transversion = calc_transition_transversion(ref, alt)
        variant_type = determine_variant_type(ref, alt)
        
        # 2. VEP and gnomAD annotation
        vep_data = {}
        annotation_status = "unannotated"
        
        if vid in vep_cache:
            vep_data = vep_cache[vid]
            annotation_status = "cached"
        elif rs_id and rs_id in vep_cache:
            vep_data = vep_cache[rs_id]
            annotation_status = "cached"
        elif source_vcf_id and source_vcf_id in vep_cache:
            # Preserves feature stability for model prediction
            vep_data = vep_cache[source_vcf_id]
            annotation_status = "cached"
        elif rs_id:
            # Live fallback
            live = fetch_live_vep(rs_id)
            if live:
                vep_data = live
                annotation_status = "api_fetched"
            else:
                annotation_status = "api_failed"
                
        raw_gene = vep_data.get("gene_symbol")
        if not raw_gene or pd.isna(raw_gene) or str(raw_gene).strip().lower() in ("nan", "none", ""):
            raw_gene = row.get("gene_hint")
        if not raw_gene or pd.isna(raw_gene) or str(raw_gene).strip().lower() in ("nan", "none", ""):
            raw_gene = "INTERGENIC"
        gene_symbol = str(raw_gene).strip()

        raw_conseq = vep_data.get("most_severe_consequence")
        if not raw_conseq or pd.isna(raw_conseq) or str(raw_conseq).strip().lower() in ("nan", "none", ""):
            raw_conseq = row.get("source_consequence")
        if not raw_conseq or pd.isna(raw_conseq) or str(raw_conseq).strip().lower() in ("nan", "none", ""):
            raw_conseq = "unknown"
        consequence = str(raw_conseq).strip()

        if annotation_status == "unannotated" and (row.get("source_consequence") or row.get("clinvar_clnsig")):
            annotation_status = "clinvar_annotated"
        
        # Frameshift / Inframe coding flags
        is_coding_frameshift = 1 if (consequence == "frameshift_variant") else 0
        is_inframe_indel = 1 if (consequence in ["inframe_deletion", "inframe_insertion"]) else 0
        
        # In silico scores and population frequencies (preserve NaN if missing)
        sift = vep_data.get("sift_score")
        polyphen = vep_data.get("polyphen_score")
        gnomad = vep_data.get("gnomad_af")
        
        sift_score = float(sift) if (sift is not None and str(sift) != "None") else np.nan
        polyphen_score = float(polyphen) if (polyphen is not None and str(polyphen) != "None") else np.nan
        gnomad_af = float(gnomad) if (gnomad is not None and str(gnomad) != "None") else np.nan
        
        # 3. ClinGen Curated Evidence
        clingen_info = clingen_lookup.get(gene_symbol, {})
        clingen_validity = clingen_info.get("classification", "Uncurated")
        clingen_moi = clingen_info.get("mode_of_inheritance", "Uncurated")
        clingen_is_definitive = 1 if (clingen_validity == "Definitive") else 0
        
        records.append({
            "variant_id_norm": vid,
            "rs_id": rs_id,
            "source_vcf_id": source_vcf_id,
            "clinvar_variation_id": row.get("clinvar_variation_id"),
            "clinvar_allele_id": row.get("clinvar_allele_id"),
            "clinvar_clnsig": row.get("clinvar_clnsig"),
            "clinvar_review_status": row.get("clinvar_review_status"),
            "clinvar_stars": row.get("clinvar_stars"),
            "clinvar_disease_names": row.get("clinvar_disease_names"),
            "cohort_type": cohort_type,
            "rs_id_status": rs_id_status,
            "rs_id_details": rs_id_details,
            "gene_symbol": gene_symbol,
            "consequence": consequence if consequence else "unknown",
            "annotation_status": annotation_status,
            # 11 Numerical features
            "ref_len": ref_len,
            "alt_len": alt_len,
            "indel_length_delta": indel_length_delta,
            "is_snv": is_snv,
            "gc_content_ref": gc_content_ref,
            "is_coding_frameshift": is_coding_frameshift,
            "is_inframe_indel": is_inframe_indel,
            "clingen_is_definitive": clingen_is_definitive,
            "sift_score": sift_score,
            "polyphen_score": polyphen_score,
            "gnomad_af": gnomad_af,
            # 3 Categorical features
            "transition_transversion": transition_transversion,
            "variant_type": variant_type,
            "clingen_moi": clingen_moi
        })
        
    return pd.DataFrame(records)

def run_vcf_inference(vcf_path: str, output_dir: str = "data/processed/inference", assembly: str = "GRCh38") -> str:
    os.makedirs(output_dir, exist_ok=True)
    
    # Step 1: Validate VCF
    val_info = validate_vcf_header(vcf_path, user_assembly=assembly)
    
    # Step 2: Parse Records
    raw_df = parse_vcf_records(vcf_path)
    if len(raw_df) == 0:
        logger.warning("No valid variant records found in VCF.")
        return ""
        
    # Step 3: Load Lookups & Models
    logger.info("Loading preprocessor, XGBoost model, ClinGen validity and VEP cache...")
    prep = joblib.load(PREPROCESSOR_PATH)
    xgb_model = joblib.load(MODEL_PATH)
    
    vep_cache = {}
    if os.path.exists(VEP_CACHE_JSON):
        with open(VEP_CACHE_JSON, "r", encoding="utf-8") as f:
            vep_cache = json.load(f)
            
    clingen_lookup = {}
    if os.path.exists(CLINGEN_CSV):
        c_df = pd.read_csv(CLINGEN_CSV)
        for _, crow in c_df.iterrows():
            gs = crow["gene_symbol"]
            if gs not in clingen_lookup:
                clingen_lookup[gs] = {
                    "classification": crow["classification"],
                    "mode_of_inheritance": crow["mode_of_inheritance"],
                    "disease_label": crow["disease_label"]
                }
                
    # Step 4: Build feature DataFrame
    cohort_type = val_info.get("cohort_type", "patient_cohort")
    feature_df = annotate_and_build_features(raw_df, vep_cache, clingen_lookup, cohort_type=cohort_type)
    
    X_input = feature_df[EXPECTED_NUM_COLS + EXPECTED_CAT_COLS]
    
    # Step 5: Apply Preprocessor & Predict
    logger.info("Transforming features via saved ColumnTransformer and scoring variants...")
    X_trans = prep.transform(X_input)
    feature_names = prep.get_feature_names_out()
    
    prioritization_scores = xgb_model.predict_proba(X_trans)[:, 1]
    
    # Step 6: Compute SHAP Explanations
    logger.info("Computing SHAP feature contributions for inference variants...")
    explainer = shap.TreeExplainer(xgb_model)
    shap_vals = explainer.shap_values(X_trans)
    
    shap_attributions = []
    for i in range(len(feature_df)):
        sample_shap = shap_vals[i]
        sample_vec = X_trans[i]
        top_indices = np.argsort(np.abs(sample_shap))[::-1][:3]
        top_contributions = []
        for idx in top_indices:
            fn = str(feature_names[idx])
            val = round(float(sample_vec[idx]), 4)
            sv = round(float(sample_shap[idx]), 4)
            effect = "Increases Model Score (+)" if sv > 0 else "Decreases Model Score (-)"
            
            # Contextual human-readable note
            row_c = feature_df.iloc[i].get("consequence", "variant")
            raw_s = feature_df.iloc[i].get("sift_score")
            raw_p = feature_df.iloc[i].get("polyphen_score")

            if fn == "num__is_snv" and val == 0.0:
                if sv > 0:
                    note = "For this prediction, the non-SNV feature contributes positively to the model output. This reflects a learned association in the training data and is not evidence of biological causality."
                else:
                    note = "For this prediction, the non-SNV feature contributes to the model output. This reflects a learned association in the training data and is not evidence of biological causality."
            elif fn == "num__is_snv" and val == 1.0:
                note = f"SNV status (is_snv=1.0) is associated with {sv:+.3f} change in model log-odds output"
            elif fn.startswith("cat__clingen_moi_") and val == 1.0:
                moi_type = fn.split("cat__clingen_moi_")[-1]
                note = f"Gene inheritance pattern ({moi_type}) is associated with {sv:+.3f} change in model log-odds output"
            elif fn == "num__sift_score":
                if pd.isna(raw_s) or raw_s is None:
                    note = f"SIFT score (imputed median {val:.3f}, not applicable/unannotated for {row_c}) is associated with {sv:+.3f} change in model log-odds output"
                else:
                    note = f"SIFT score ({val}) is associated with {sv:+.3f} change in model log-odds output"
            elif fn == "num__polyphen_score":
                if pd.isna(raw_p) or raw_p is None:
                    note = f"PolyPhen score (imputed median {val:.3f}, not applicable/unannotated for {row_c}) is associated with {sv:+.3f} change in model log-odds output"
                else:
                    note = f"PolyPhen score ({val}) is associated with {sv:+.3f} change in model log-odds output"
            elif fn == "num__gnomad_af":
                note = f"gnomAD allele frequency ({val}) is associated with {sv:+.3f} change in model log-odds output"
            elif fn == "num__clingen_is_definitive":
                if val == 1.0:
                    note = f"Presence of definitive ClinGen curation (val=1.0) is associated with {sv:+.3f} change in model log-odds output"
                else:
                    note = f"Absence of definitive ClinGen curation (val=0.0) is associated with {sv:+.3f} change in model log-odds output"
            elif fn == "num__ref_len":
                note = f"Reference allele length (ref_len={val}) is associated with {sv:+.3f} change in model log-odds output"
            elif fn == "num__alt_len":
                note = f"Alternate allele length (alt_len={val}) is associated with {sv:+.3f} change in model log-odds output"
            elif fn == "num__indel_length_delta":
                note = f"Indel length change (delta={val}) is associated with {sv:+.3f} change in model log-odds output"
            elif fn == "num__gc_content_ref":
                note = f"Reference GC content ({val}) is associated with {sv:+.3f} change in model log-odds output"
            elif fn == "num__is_coding_frameshift":
                state = "coding frameshift (val=1.0)" if val == 1.0 else "non-frameshift (val=0.0)"
                note = f"Frameshift status ({state}) is associated with {sv:+.3f} change in model log-odds output"
            elif fn == "num__is_inframe_indel":
                state = "inframe indel (val=1.0)" if val == 1.0 else "non-inframe (val=0.0)"
                note = f"Inframe indel status ({state}) is associated with {sv:+.3f} change in model log-odds output"
            else:
                note = f"{fn} = {val} is associated with {sv:+.3f} change in model log-odds output"
                
            top_contributions.append({
                "feature": fn,
                "feature_value": val,
                "shap_log_odds": sv,
                "effect_on_score": effect,
                "interpretation": note
            })
        shap_attributions.append(top_contributions)
        
    # Step 7: Build Prioritized Table
    feature_df["prioritization_score"] = [round(float(s), 4) for s in prioritization_scores]
    feature_df["model_classification"] = [
        "High Model Priority" if s >= 0.50 else "Lower Model Priority"
        for s in prioritization_scores
    ]
    feature_df["top_shap_features"] = shap_attributions
    feature_df["clingen_evidence_status"] = [
        clingen_lookup.get(g, {}).get("classification", "No ClinGen Curation")
        for g in feature_df["gene_symbol"]
    ]
    
    # Sort by prioritization score descending
    ranked_df = feature_df.sort_values("prioritization_score", ascending=False).reset_index(drop=True)
    ranked_df.insert(0, "priority_rank", range(1, len(ranked_df) + 1))
    
    # Step 8: Save Outputs
    base_name = os.path.basename(vcf_path)
    if base_name.endswith(".vcf.gz"):
        base_name = base_name[:-7]
    elif base_name.endswith(".vcf"):
        base_name = base_name[:-4]
    else:
        base_name = os.path.splitext(base_name)[0]
    out_csv = os.path.join(output_dir, f"{base_name}_prioritized.csv")
    out_json = os.path.join(output_dir, f"{base_name}_prioritized.json")
    
    export_cols = [
        "priority_rank", "variant_id_norm", "rs_id", "source_vcf_id", "clinvar_variation_id",
        "clinvar_clnsig", "clinvar_review_status", "clinvar_stars", "clinvar_disease_names",
        "cohort_type", "rs_id_status", "gene_symbol", "consequence", "prioritization_score",
        "model_classification", "clingen_evidence_status", "annotation_status", "is_snv",
        "sift_score", "polyphen_score", "gnomad_af", "top_shap_features"
    ]
    ranked_df[export_cols].to_csv(out_csv, index=False)
    
    disclaimer = (
        "DISCLAIMER: This analysis dataset represents an authoritative ClinVar reference catalogue. "
        "Prioritization scores (0.0 to 1.0) represent computational ranking scores from gradient-boosted decision trees "
        "and do NOT override, replace, or modify authoritative ClinVar consensus classifications."
        if cohort_type == "clinvar_catalogue"
        else (
            "DISCLAIMER: Prioritization scores represent mathematical ranking scores (0.0 to 1.0) "
            "from gradient-boosted decision trees. They are NOT clinical diagnostic probabilities "
            "or proof of disease causality. Clinical confirmation requires formal ACMG/AMP curation."
        )
    )
    
    json_records = []
    for rec in ranked_df.to_dict(orient="records"):
        cleaned = {}
        for k, v in rec.items():
            if isinstance(v, float) and math.isnan(v):
                cleaned[k] = None
            elif pd.isna(v) if not isinstance(v, (list, dict)) else False:
                cleaned[k] = None
            else:
                cleaned[k] = v
        json_records.append(cleaned)

    json_payload = {
        "metadata": {
            "input_vcf": os.path.abspath(vcf_path),
            "reference_assembly": val_info["effective_assembly"],
            "cohort_type": cohort_type,
            "model_champion": "XGBoost (Gene-Held-Out Split 2)",
            "total_variants_scored": len(ranked_df),
            "generated_timestamp": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
            "clinical_disclaimer": disclaimer
        },
        "ranked_candidates": json_records
    }
    
    with open(out_json, "w", encoding="utf-8") as f:
        json.dump(json_payload, f, indent=2)
        
    logger.info(f"Prioritization completed successfully!")
    logger.info(f"Saved ranked CSV: {out_csv}")
    logger.info(f"Saved ranked JSON: {out_json}")
    return out_csv

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="GeneCopilot AI - VCF Inference Pipeline")
    parser.add_argument("--vcf", required=True, help="Path to input VCF file (GRCh38)")
    parser.add_argument("--output", default="data/processed/inference", help="Output directory")
    parser.add_argument("--assembly", default="GRCh38", help="Reference genome assembly (default: GRCh38)")
    
    args = parser.parse_args()
    run_vcf_inference(args.vcf, args.output, args.assembly)
