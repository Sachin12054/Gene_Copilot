"""
backend/app/services/annotation_service.py
-------------------------------------------
Evaluates and structures genomic annotation status, sources, and biological applicability
for variant raw input features (specifically SIFT, PolyPhen-2, gnomAD AF, sequence-derived
features, and ClinGen curation).

Enforces the 5 canonical annotation states:
1. "available": Validated annotation value retrieved from authoritative source.
2. "not_applicable": Annotation biologically does not apply to the variant
   (e.g., SIFT and PolyPhen-2 evaluate single amino acid substitutions;
   for frameshift, stop-gained, synonymous, or intronic variants, they are Not Applicable).
3. "not_found": Successful lookup did not return a matching annotation
   (e.g., allele unobserved in gnomAD reference population cohort, or allele mismatch).
4. "lookup_failed": Annotation source could not be reached or returned an error.
5. "not_retrieved": External lookup has not been attempted for this variant.

Never imputes zero or fabricates values. Preserves true nulls.
"""

import math
from typing import Dict, Any, Optional

NON_MISSENSE_CONSEQUENCES = {
    "frameshift_variant",
    "stop_gained",
    "synonymous_variant",
    "intron_variant",
    "inframe_deletion",
    "inframe_insertion",
    "splice_donor_variant",
    "splice_acceptor_variant",
    "splice_region_variant",
    "5_prime_UTR_variant",
    "3_prime_UTR_variant",
    "non_coding_transcript_exon_variant",
    "intergenic_variant",
    "upstream_gene_variant",
    "downstream_gene_variant",
    "start_lost",
    "stop_lost"
}

MISSENSE_CONSEQUENCES = {
    "missense_variant",
    "protein_altering_variant"
}

class AnnotationService:
    @staticmethod
    def is_nan_or_none(val: Any) -> bool:
        if val is None:
            return True
        if isinstance(val, float) and math.isnan(val):
            return True
        if str(val).strip().lower() in ("nan", "none", ".", ""):
            return True
        return False

    @classmethod
    def evaluate_feature_annotations(
        cls,
        chrom: str,
        pos: int,
        ref: str,
        alt: str,
        consequence: str,
        annotation_status: str,
        rs_id_status: str,
        raw_features: Dict[str, Any],
        gene_symbol: str = "UNKNOWN",
        clingen_evidence_status: str = "Uncurated"
    ) -> Dict[str, Dict[str, Any]]:
        """
        Determines the explicit status, authoritative source, and scientific rationale
        for all 14 input features.
        """
        consequence_clean = str(consequence).strip().lower() if consequence else "unknown"
        ann_status_clean = str(annotation_status).strip().lower() if annotation_status else "unannotated"
        rs_status_clean = str(rs_id_status).strip().lower() if rs_id_status else "unverified"
        
        feature_details: Dict[str, Dict[str, Any]] = {}
        
        # 1. Sequence-derived features
        seq_features = [
            ("ref_len", "Length of genomic reference allele"),
            ("alt_len", "Length of genomic alternate allele"),
            ("indel_length_delta", "Genomic length difference (ALT length - REF length)"),
            ("is_snv", "Single nucleotide variant indicator (1 if REF and ALT are 1 bp, else 0)"),
            ("gc_content_ref", "GC nucleotide content proportion of reference allele"),
            ("transition_transversion", "Substitution category (Transition, Transversion, or Non-SNV)"),
            ("variant_type", "Genomic structural type (SNV, Deletion, Insertion, Indel)")
        ]
        
        for feat_name, desc in seq_features:
            val = raw_features.get(feat_name)
            is_miss = cls.is_nan_or_none(val)
            clean_val = None if is_miss else val
            feature_details[feat_name] = {
                "feature_name": feat_name,
                "value": clean_val,
                "status": "available" if not is_miss else "not_retrieved",
                "status_label": "Available (Sequence)" if not is_miss else "Not retrieved",
                "source": "Derived from genomic sequence",
                "source_assembly": "GRCh38",
                "reason": desc,
                "is_missing": is_miss,
                "allele_confirmed": True
            }

        # 2. Consequence-derived features
        coding_features = [
            ("is_coding_frameshift", "frameshift_variant"),
            ("is_inframe_indel", "inframe_indel")
        ]
        for feat_name, ctype in coding_features:
            val = raw_features.get(feat_name)
            is_miss = cls.is_nan_or_none(val)
            clean_val = None if is_miss else val
            
            if ann_status_clean == "api_failed":
                st = "lookup_failed"
                st_label = "Lookup failed"
                reason = "Consequence annotation lookup failed (Ensembl VEP API error/timeout)."
            elif ann_status_clean == "clinvar_annotated":
                st = "available"
                st_label = "Available (ClinVar / Sequence)"
                reason = f"Derived from authoritative ClinVar/Sequence consequence: {consequence}"
            elif ann_status_clean in ("cached", "api_fetched"):
                st = "available"
                st_label = "Available (Ensembl VEP)"
                reason = f"Derived from validated Ensembl VEP transcript consequence: {consequence}"
            else:
                st = "not_retrieved"
                st_label = "Not retrieved"
                reason = "Consequence lookup has not been attempted for this variant."
                
            feature_details[feat_name] = {
                "feature_name": feat_name,
                "value": clean_val,
                "status": st,
                "status_label": st_label,
                "source": "Ensembl VEP (GRCh38)",
                "source_assembly": "GRCh38",
                "reason": reason,
                "is_missing": is_miss,
                "allele_confirmed": True
            }

        # 3. ClinGen Curated Evidence
        clingen_is_def_val = raw_features.get("clingen_is_definitive")
        clingen_moi_val = raw_features.get("clingen_moi")
        clingen_curated = (
            clingen_evidence_status not in ("No ClinGen Curation", "Uncurated", "unknown", "")
            and not cls.is_nan_or_none(clingen_is_def_val)
        )
        
        feature_details["clingen_is_definitive"] = {
            "feature_name": "clingen_is_definitive",
            "value": None if cls.is_nan_or_none(clingen_is_def_val) else clingen_is_def_val,
            "status": "available" if clingen_curated else "not_found",
            "status_label": "Available (ClinGen)" if clingen_curated else "Not curated in ClinGen",
            "source": "ClinGen Gene-Disease Validity (GRCh38)",
            "source_assembly": "GRCh38",
            "reason": (
                f"Gene '{gene_symbol}' has ClinGen curation ({clingen_evidence_status})"
                if clingen_curated else
                f"Gene '{gene_symbol}' has no curated entry in ClinGen Gene-Disease Validity database."
            ),
            "is_missing": not clingen_curated,
            "allele_confirmed": True
        }
        
        feature_details["clingen_moi"] = {
            "feature_name": "clingen_moi",
            "value": None if cls.is_nan_or_none(clingen_moi_val) else clingen_moi_val,
            "status": "available" if clingen_curated else "not_found",
            "status_label": "Available (ClinGen)" if clingen_curated else "Not curated in ClinGen",
            "source": "ClinGen Gene-Disease Validity (GRCh38)",
            "source_assembly": "GRCh38",
            "reason": (
                f"Mode of inheritance '{clingen_moi_val}' curated by ClinGen expert panel"
                if clingen_curated else
                f"Mode of inheritance uncurated for gene '{gene_symbol}' in ClinGen database."
            ),
            "is_missing": not clingen_curated,
            "allele_confirmed": True
        }

        # 4. In Silico Pathogenicity: sift_score & polyphen_score
        is_allele_mismatch = (rs_status_clean == "mismatch")
        is_non_missense = consequence_clean in NON_MISSENSE_CONSEQUENCES
        is_missense = consequence_clean in MISSENSE_CONSEQUENCES

        for tool_name, algo_name in [("sift_score", "SIFT"), ("polyphen_score", "PolyPhen-2")]:
            raw_val = raw_features.get(tool_name)
            is_miss = cls.is_nan_or_none(raw_val)

            if is_allele_mismatch:
                feature_details[tool_name] = {
                    "feature_name": tool_name,
                    "value": None,
                    "status": "not_found",
                    "status_label": "Not found (Allele mismatch)",
                    "source": "Ensembl VEP (GRCh38)",
                    "source_assembly": "GRCh38",
                    "reason": f"Identifier allele mismatch: source record belongs to a different alternate allele; {algo_name} score not associated.",
                    "is_missing": True,
                    "allele_confirmed": False
                }
            elif is_non_missense:
                formatted_c = consequence_clean.replace("_", " ")
                if not formatted_c.endswith("variant"):
                    formatted_c = f"{formatted_c} variant"
                feature_details[tool_name] = {
                    "feature_name": tool_name,
                    "value": None,
                    "status": "not_applicable",
                    "status_label": "Not applicable (Non-missense)",
                    "source": "Ensembl VEP (GRCh38)",
                    "source_assembly": "GRCh38",
                    "reason": f"{algo_name} evaluates single amino acid substitutions; not applicable to {formatted_c}.",
                    "is_missing": True,
                    "allele_confirmed": True
                }
            elif not is_miss:
                feature_details[tool_name] = {
                    "feature_name": tool_name,
                    "value": float(raw_val),
                    "status": "available",
                    "status_label": f"Available (Ensembl VEP)",
                    "source": "Ensembl VEP (GRCh38)",
                    "source_assembly": "GRCh38",
                    "reason": f"Validated {algo_name} prediction retrieved from Ensembl VEP (GRCh38).",
                    "is_missing": False,
                    "allele_confirmed": True
                }
            elif ann_status_clean == "api_failed":
                feature_details[tool_name] = {
                    "feature_name": tool_name,
                    "value": None,
                    "status": "lookup_failed",
                    "status_label": "Lookup failed",
                    "source": "Ensembl VEP (GRCh38)",
                    "source_assembly": "GRCh38",
                    "reason": f"Ensembl VEP REST API lookup failed or timed out for {algo_name}.",
                    "is_missing": True,
                    "allele_confirmed": True
                }
            elif ann_status_clean in ("cached", "api_fetched"):
                feature_details[tool_name] = {
                    "feature_name": tool_name,
                    "value": None,
                    "status": "not_found",
                    "status_label": "Not found in VEP",
                    "source": "Ensembl VEP (GRCh38)",
                    "source_assembly": "GRCh38",
                    "reason": f"Transcript position has no precomputed {algo_name} score in Ensembl VEP.",
                    "is_missing": True,
                    "allele_confirmed": True
                }
            else:
                feature_details[tool_name] = {
                    "feature_name": tool_name,
                    "value": None,
                    "status": "not_retrieved",
                    "status_label": "Not retrieved",
                    "source": "Ensembl VEP (GRCh38)",
                    "source_assembly": "GRCh38",
                    "reason": f"Annotation lookup not attempted for {algo_name}.",
                    "is_missing": True,
                    "allele_confirmed": True
                }

        # 5. Population Frequency: gnomad_af
        raw_gnomad = raw_features.get("gnomad_af")
        gnomad_is_miss = cls.is_nan_or_none(raw_gnomad)

        if is_allele_mismatch:
            feature_details["gnomad_af"] = {
                "feature_name": "gnomad_af",
                "value": None,
                "status": "not_found",
                "status_label": "Not found (Allele mismatch)",
                "source": "gnomAD v3.1.2 (via Ensembl VEP)",
                "source_assembly": "GRCh38",
                "reason": "Identifier allele mismatch: source record belongs to a different alternate allele; gnomAD frequency not associated.",
                "is_missing": True,
                "allele_confirmed": False
            }
        elif not gnomad_is_miss:
            feature_details["gnomad_af"] = {
                "feature_name": "gnomad_af",
                "value": float(raw_gnomad),
                "status": "available",
                "status_label": "Available (gnomAD)",
                "source": "gnomAD v3.1.2 (via Ensembl VEP)",
                "source_assembly": "GRCh38",
                "reason": "Observed alternate allele frequency in gnomAD reference population cohort (GRCh38).",
                "is_missing": False,
                "allele_confirmed": True
            }
        elif ann_status_clean == "api_failed":
            feature_details["gnomad_af"] = {
                "feature_name": "gnomad_af",
                "value": None,
                "status": "lookup_failed",
                "status_label": "Lookup failed",
                "source": "gnomAD v3.1.2 (via Ensembl VEP)",
                "source_assembly": "GRCh38",
                "reason": "gnomAD population frequency lookup failed or timed out.",
                "is_missing": True,
                "allele_confirmed": True
            }
        elif ann_status_clean in ("cached", "api_fetched"):
            feature_details["gnomad_af"] = {
                "feature_name": "gnomad_af",
                "value": None,
                "status": "not_found",
                "status_label": "Not found in cohort",
                "source": "gnomAD v3.1.2 (via Ensembl VEP)",
                "source_assembly": "GRCh38",
                "reason": "Variant allele not observed in gnomAD population reference cohort (unobserved / ultra-rare allele).",
                "is_missing": True,
                "allele_confirmed": True
            }
        else:
            feature_details["gnomad_af"] = {
                "feature_name": "gnomad_af",
                "value": None,
                "status": "not_retrieved",
                "status_label": "Not retrieved",
                "source": "gnomAD v3.1.2 (via Ensembl VEP)",
                "source_assembly": "GRCh38",
                "reason": "gnomAD population frequency lookup not attempted for this variant.",
                "is_missing": True,
                "allele_confirmed": True
            }

        return feature_details
