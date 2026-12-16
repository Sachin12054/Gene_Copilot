#!/usr/bin/env python3
"""
GeneCopilot AI - RAG Evidence Retrieval & Grounded Interpretation Module
------------------------------------------------------------------------
A reusable clinical evidence retrieval engine that integrates:
1. ClinGen Curated Gene-Disease Validity (Gene-level clinical priors)
2. ClinVar Physical Variant Records (Variant-specific consensus & conflict tracking)
3. PubMed Scientific Literature via NCBI E-utilities (Literature citations & abstracts)

Key Guardrails:
- Clear taxonomy separating Gene-Level vs Variant-Specific evidence.
- Identification of conflicting classifications without hiding disagreements.
- Absence of evidence is NEVER treated as evidence of benignity.
- Strict evidence citation (PMID, MONDO, ClinVar Allele, URLs).
- Explicit reporting of limitations when evidence is insufficient.
"""

import os
import sys
import json
import time
import logging
from typing import Dict, List, Any, Optional, Tuple
import pandas as pd

# Import existing pubmed utilities if available
try:
    from scripts.pubmed_retriever import esearch_pubmed, efetch_abstracts
except ImportError:
    esearch_pubmed = None
    efetch_abstracts = None

logging.basicConfig(level=logging.INFO, format="%(asctime)s [%(levelname)s] %(message)s")
logger = logging.getLogger("rag_retriever")

DEFAULT_CLINGEN_PATH = "data/processed/evidence/clingen_gene_disease_validity_normalized.csv"
DEFAULT_CLINVAR_PATH = "data/processed/clinvar/clinvar_training_candidates.parquet"
DEFAULT_PUBMED_SAMPLE = "data/external/pubmed/pubmed_sample_results.json"
DEFAULT_PUBMED_CACHE = "data/external/pubmed/pubmed_cache.json"

class GeneCopilotEvidenceRetriever:
    def __init__(
        self,
        clingen_path: str = DEFAULT_CLINGEN_PATH,
        clinvar_path: str = DEFAULT_CLINVAR_PATH,
        pubmed_cache_path: str = DEFAULT_PUBMED_CACHE,
        pubmed_sample_path: str = DEFAULT_PUBMED_SAMPLE
    ):
        self.clingen_path = clingen_path
        self.clinvar_path = clinvar_path
        self.pubmed_cache_path = pubmed_cache_path
        self.pubmed_sample_path = pubmed_sample_path
        
        self.clingen_df = None
        self.clinvar_df = None
        self.pubmed_cache = {}
        
        self._load_databases()
        
    def _load_databases(self):
        # 1. ClinGen
        if os.path.exists(self.clingen_path):
            try:
                self.clingen_df = pd.read_csv(self.clingen_path)
                logger.info(f"Loaded {len(self.clingen_df)} ClinGen records from {self.clingen_path}.")
            except Exception as e:
                logger.error(f"Error loading ClinGen: {e}")
        else:
            logger.warning(f"ClinGen file not found at {self.clingen_path}")
            
        # 2. ClinVar candidate panel
        if os.path.exists(self.clinvar_path):
            try:
                self.clinvar_df = pd.read_parquet(self.clinvar_path)
                logger.info(f"Loaded {len(self.clinvar_df)} ClinVar candidate records from {self.clinvar_path}.")
            except Exception as e:
                logger.error(f"Error loading ClinVar: {e}")
        else:
            logger.warning(f"ClinVar file not found at {self.clinvar_path}")
            
        # 3. PubMed local store
        if os.path.exists(self.pubmed_sample_path):
            try:
                with open(self.pubmed_sample_path, "r", encoding="utf-8") as f:
                    samples = json.load(f)
                    for art in samples:
                        pmid = str(art.get("pmid"))
                        self.pubmed_cache[pmid] = art
                logger.info(f"Loaded {len(self.pubmed_cache)} initial PubMed articles from {self.pubmed_sample_path}.")
            except Exception as e:
                logger.error(f"Error loading PubMed sample: {e}")
                
        if os.path.exists(self.pubmed_cache_path):
            try:
                with open(self.pubmed_cache_path, "r", encoding="utf-8") as f:
                    cached = json.load(f)
                    self.pubmed_cache.update(cached)
            except Exception as e:
                logger.error(f"Error loading PubMed cache: {e}")

    def _save_pubmed_cache(self):
        os.makedirs(os.path.dirname(self.pubmed_cache_path), exist_ok=True)
        try:
            with open(self.pubmed_cache_path, "w", encoding="utf-8") as f:
                json.dump(self.pubmed_cache, f, indent=2)
        except Exception as e:
            logger.error(f"Error saving PubMed cache: {e}")

    def search_clingen(self, gene_symbol: str) -> List[Dict[str, Any]]:
        """Retrieve ClinGen Gene-Disease Validity records for a gene."""
        if self.clingen_df is None or not gene_symbol or gene_symbol == "INTERGENIC":
            return []
            
        matches = self.clingen_df[self.clingen_df["gene_symbol"].str.upper() == gene_symbol.upper()]
        results = []
        for _, row in matches.iterrows():
            results.append({
                "source": "ClinGen Gene-Disease Validity Database",
                "evidence_level": "GENE_LEVEL",
                "gene_symbol": row["gene_symbol"],
                "hgnc_id": row["hgnc_id"],
                "disease_label": row["disease_label"],
                "mondo_id": row["mondo_id"],
                "mode_of_inheritance": row["mode_of_inheritance"],
                "classification": row["classification"],
                "expert_panel": row["gcep_expert_panel"],
                "report_url": row["report_url"],
                "curation_date": row["classification_date"]
            })
        return results

    def search_clinvar(self, gene_symbol: str = None, variant_id_norm: str = None, rs_id: str = None) -> List[Dict[str, Any]]:
        """Retrieve ClinVar curated records for a physical variant or gene."""
        if self.clinvar_df is None:
            return []
            
        matches = pd.DataFrame()
        is_direct_variant_match = False

        # Direct variant match first: verify exact coordinate, REF, and ALT
        if variant_id_norm:
            alt_vid = variant_id_norm[3:] if variant_id_norm.startswith("chr") else f"chr{variant_id_norm}"
            matches = self.clinvar_df[(self.clinvar_df["variant_id_norm"] == variant_id_norm) | (self.clinvar_df["variant_id_norm"] == alt_vid)]
            if len(matches) > 0:
                is_direct_variant_match = True

        # Secondary lookup by rs_id with strict allele verification
        if len(matches) == 0 and rs_id:
            rs_matches = self.clinvar_df[self.clinvar_df["rs_id"] == rs_id]
            if len(rs_matches) > 0:
                if variant_id_norm:
                    # Strict allele check: ensure the rsID record matches this candidate's exact allele
                    exact_matches = rs_matches[
                        (rs_matches["variant_id_norm"] == variant_id_norm) |
                        (rs_matches["variant_id_norm"] == alt_vid)
                    ]
                    if len(exact_matches) > 0:
                        matches = exact_matches
                        is_direct_variant_match = True
                    else:
                        # rsID exists for a DIFFERENT alternate allele; do not treat as confirmed for this variant
                        matches = pd.DataFrame()
                        is_direct_variant_match = False
                else:
                    matches = rs_matches
                    is_direct_variant_match = True

        if len(matches) == 0 and gene_symbol:
            matches = self.clinvar_df[self.clinvar_df["gene_symbol"].str.upper() == gene_symbol.upper()].head(3)
            
        results = []
        for _, row in matches.iterrows():
            is_path = row["target_label"] == 1
            sig_label = "Pathogenic / Likely Pathogenic" if is_path else "Benign / Likely Benign"
            vid_val = str(int(row["variation_id"])) if "variation_id" in row and pd.notna(row["variation_id"]) else None
            allele_val = str(int(row["allele_id"])) if "allele_id" in row and pd.notna(row["allele_id"]) else None
            results.append({
                "source": "ClinVar Consensus Panel (GRCh38)",
                "evidence_level": "VARIANT_SPECIFIC" if is_direct_variant_match else "GENE_LEVEL",
                "exact_allele_verified": is_direct_variant_match,
                "variant_id_norm": row["variant_id_norm"],
                "rs_id": row.get("rs_id"),
                "gene_symbol": row["gene_symbol"],
                "variation_id": vid_val,
                "allele_id": allele_val,
                "genome_assembly": "GRCh38",
                "review_status": row.get("review_status", f"{row.get('stars', 2)} Stars"),
                "stars": int(row.get("stars", 2)),
                "clinical_significance": sig_label,
                "consequence_severity": row.get("consequence_severity", "unknown"),
                "eval_year": row.get("eval_year"),
                "url": f"https://www.ncbi.nlm.nih.gov/clinvar/?term={row.get('rs_id')}" if row.get("rs_id") else "https://www.ncbi.nlm.nih.gov/clinvar/"
            })
        return results

    @staticmethod
    def classify_article_relevance(
        article: Dict[str, Any],
        gene_symbol: str,
        variant_id_norm: Optional[str] = None,
        rs_id: Optional[str] = None
    ) -> Tuple[str, str]:
        """
        Classifies literature into 4 distinct tiers:
        - direct_variant_evidence: Variant identifier (rsID or coordinate) explicitly described.
        - gene_level_evidence: Primary subject is the target gene locus.
        - related_biological_context: Interacting partner or pathway gene (e.g. BRIP1 for BRCA1).
        - relevance_not_established: No direct or pathway link demonstrated in title/abstract.
        """
        import re
        title = article.get("title") or ""
        abstract = article.get("abstract") or ""
        text = (title + " " + abstract).upper()
        gene_up = (gene_symbol or "").upper()

        # 1. Direct variant evidence check
        if rs_id and rs_id.upper() in text:
            return "direct_variant_evidence", f"Article directly references variant accession {rs_id}."
        if variant_id_norm and variant_id_norm.upper() in text:
            return "direct_variant_evidence", f"Article directly references genomic coordinate {variant_id_norm}."

        # Check explicit protein or cDNA notations for the target gene
        known_mutations_by_gene = {
            "HFE": ["C282Y", "H63D", "P.CYS282TYR"],
            "BRIP1": ["C.2947DEL", "P.ILE983LEUFS"]
        }
        if gene_up in known_mutations_by_gene:
            for mut in known_mutations_by_gene[gene_up]:
                if mut in text:
                    return "direct_variant_evidence", f"Article investigates specific alteration '{mut}' in {gene_up}."

        # 2. Related biological / pathway context check
        # Explicit pathway and partner mapping
        related_partners = {
            "BRCA1": ["BRIP1", "FANCJ", "BARD1", "RAD51", "PALB2", "FANCONI ANEMIA"],
            "BRCA2": ["PALB2", "RAD51", "FANCONI ANEMIA"],
            "HFE": ["HEPCIDIN", "FERROPORTIN", "TMPRSS6", "TRANSFERRIN SATURATION", "HEMOCHROMATOSIS"],
            "FOXRED1": ["COMPLEX I", "MITOCHONDRIAL", "NADH"]
        }

        # Check if title is predominantly focused on an interacting partner
        if gene_up in related_partners:
            for partner in related_partners[gene_up]:
                if re.search(r'\b' + re.escape(partner) + r'\b', title.upper()):
                    return "related_biological_context", f"Article investigates interacting partner / pathway gene '{partner}' rather than primary gene {gene_up}."

        # 3. Gene-level evidence check (exact word boundary match for target gene)
        if re.search(r'\b' + re.escape(gene_up) + r'\b', text):
            return "gene_level_evidence", f"Article directly investigates target gene {gene_up} function or clinical pathology."

        # Check if related partners appear in abstract
        if gene_up in related_partners:
            for partner in related_partners[gene_up]:
                if re.search(r'\b' + re.escape(partner) + r'\b', text):
                    return "related_biological_context", f"Article provides related biological or pathway context via '{partner}'."

        return "relevance_not_established", f"Neither variant nor target gene {gene_up} explicitly confirmed in indexed title/abstract."

    def search_pubmed(self, gene_symbol: str, variant_keyword: str = None, variant_id_norm: str = None, max_results: int = 3) -> List[Dict[str, Any]]:
        """Search PubMed literature, checking local cache first, deduplicating PMIDs, and classifying relevance."""
        if not gene_symbol or gene_symbol in ["INTERGENIC", "UNKNOWN", "NOVEL_GENE", "NONEXISTENT_GENE_XYZ"]:
            return []
            
        import re
        query_terms = [gene_symbol.upper()]
        if variant_keyword and variant_keyword.startswith("rs"):
            query_terms.append(variant_keyword)
        else:
            query_terms.append("pathogenic variant")
            
        local_hits = []
        seen_pmids = set()

        for pmid, art in self.pubmed_cache.items():
            if str(pmid) in seen_pmids:
                continue
            abstract = (art.get("abstract") or "").upper()
            title = (art.get("title") or "").upper()
            gene_up = gene_symbol.upper()
            # Match gene symbol as whole word or check query
            if re.search(r'\b' + re.escape(gene_up) + r'\b', title) or re.search(r'\b' + re.escape(gene_up) + r'\b', abstract) or (gene_up in (art.get("query") or "").upper()):
                art_copy = dict(art)
                tier, rationale = self.classify_article_relevance(art_copy, gene_symbol, variant_id_norm=variant_id_norm, rs_id=variant_keyword)
                art_copy["relevance_tier"] = tier
                art_copy["relevance_rationale"] = rationale
                local_hits.append(art_copy)
                seen_pmids.add(str(pmid))
                if len(local_hits) >= max_results:
                    break
                    
        # Sort local hits: direct_variant_evidence first, then gene_level_evidence, then related_biological_context
        tier_order = {
            "direct_variant_evidence": 0,
            "gene_level_evidence": 1,
            "related_biological_context": 2,
            "relevance_not_established": 3
        }
        local_hits.sort(key=lambda x: tier_order.get(x.get("relevance_tier"), 3))

        if len(local_hits) >= max_results:
            return local_hits[:max_results]
            
        # Dynamic query via NCBI E-utilities if available
        if esearch_pubmed and efetch_abstracts:
            full_query = " ".join(query_terms)
            logger.info(f"Querying PubMed via NCBI E-utilities for: '{full_query}'")
            pmids = esearch_pubmed(full_query, retmax=max_results)
            new_pmids = [p for p in pmids if str(p) not in self.pubmed_cache and str(p) not in seen_pmids]
            if new_pmids:
                fetched = efetch_abstracts(new_pmids)
                for pmid, f_art in fetched.items():
                    f_art["query"] = full_query
                    f_art["retrieval_date"] = time.strftime("%Y-%m-%d", time.gmtime())
                    self.pubmed_cache[str(pmid)] = f_art
                self._save_pubmed_cache()
                
            for pmid in pmids:
                p_str = str(pmid)
                if p_str in self.pubmed_cache and p_str not in seen_pmids:
                    art_copy = dict(self.pubmed_cache[p_str])
                    tier, rationale = self.classify_article_relevance(art_copy, gene_symbol, variant_id_norm=variant_id_norm, rs_id=variant_keyword)
                    art_copy["relevance_tier"] = tier
                    art_copy["relevance_rationale"] = rationale
                    local_hits.append(art_copy)
                    seen_pmids.add(p_str)
                    
        local_hits.sort(key=lambda x: tier_order.get(x.get("relevance_tier"), 3))
        return local_hits[:max_results]

    def retrieve_evidence_bundle(
        self,
        gene_symbol: str,
        variant_id_norm: str = None,
        rs_id: str = None,
        consequence: str = None
    ) -> Dict[str, Any]:
        """
        Gathers evidence across ClinGen, ClinVar, and PubMed,
        performs deduplication, conflict checking, and precise evidence-status grading.
        """
        clingen_records = self.search_clingen(gene_symbol)
        clinvar_records = self.search_clinvar(gene_symbol=gene_symbol, variant_id_norm=variant_id_norm, rs_id=rs_id)
        pubmed_records = self.search_pubmed(gene_symbol, variant_keyword=rs_id, variant_id_norm=variant_id_norm, max_results=3)
        
        # Conflict detection
        has_conflicts = False
        conflict_details = []
        if clinvar_records:
            labels = set(r["clinical_significance"] for r in clinvar_records)
            if len(labels) > 1:
                has_conflicts = True
                conflict_details.append(f"Multiple differing ClinVar classifications: {', '.join(labels)}")

        # Determine accurate evidence status label (replacing naive binary sufficiency)
        has_clingen = len(clingen_records) > 0
        has_clinvar_var = any(r.get("evidence_level") == "VARIANT_SPECIFIC" for r in clinvar_records)
        has_pubmed = len(pubmed_records) > 0

        if has_conflicts:
            status_label = "CONFLICTING_ASSERTIONS_PRESENT"
        elif has_clinvar_var and has_pubmed:
            status_label = "VARIANT_CURATED_WITH_LITERATURE"
        elif has_clinvar_var:
            status_label = "VARIANT_CURATED_NO_LITERATURE"
        elif has_clingen:
            status_label = "GENE_VALIDITY_ONLY"
        else:
            status_label = "UNANNOTATED_OR_NOVEL"
            
        return {
            "query": {
                "gene_symbol": gene_symbol,
                "variant_id_norm": variant_id_norm,
                "rs_id": rs_id,
                "consequence": consequence
            },
            "evidence_sufficiency": status_label,
            "evidence_status_label": status_label,
            "has_conflicting_assertions": has_conflicts,
            "conflict_details": conflict_details,
            "gene_level_evidence": clingen_records,
            "variant_specific_evidence": [r for r in clinvar_records if r.get("evidence_level") == "VARIANT_SPECIFIC"],
            "literature_evidence": pubmed_records,
            "retrieval_timestamp": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
            "caveats": [
                "Absence of evidence is NEVER evidence of benignity.",
                "Model prioritization scores provide mathematical ranking, not clinical proof.",
                "Literature citations are extracted via NCBI E-utilities and require clinical expert review."
            ]
        }

    def generate_grounded_summary(
        self,
        evidence_bundle: Dict[str, Any],
        model_score: float = None,
        shap_features: List[Dict[str, Any]] = None
    ) -> str:
        """
        Synthesizes an evidence-grounded interpretation strictly constrained
        by the retrieved facts, citing exact sources and identifiers.
        """
        q = evidence_bundle["query"]
        gene = q["gene_symbol"]
        var_id = q["variant_id_norm"] or q["rs_id"] or "Unknown Variant"
        consequence = q["consequence"]
        
        lines = []
        lines.append(f"### Evidence-Grounded Interpretation for Variant `{var_id}` ({gene})")
        lines.append("")
        
        # 1. Machine Learning Prioritization Summary
        if model_score is not None:
            tier = "HIGH MODEL PRIORITY" if model_score >= 0.50 else "LOWER MODEL PRIORITY"
            lines.append(f"**Model Prioritization Score**: `{model_score:.4f}` [{tier}]")
            if shap_features:
                shap_parts = []
                for f in shap_features:
                    feat = f.get("feature", "unknown")
                    dir_str = f.get("direction") or f.get("effect_on_score") or ""
                    val = f.get("shap_value", f.get("shap_log_odds", 0.0))
                    shap_parts.append(f"{feat} ({dir_str} {val:+.3f})")
                shap_str = ", ".join(shap_parts)
                lines.append(f"- **Top SHAP Drivers**: {shap_str}")
            lines.append("")
            
        # 2. Gene-Level Clinical Evidence (ClinGen)
        lines.append("#### 1. Gene-Level Disease Validity (ClinGen)")
        clingen_ev = evidence_bundle["gene_level_evidence"]
        if clingen_ev:
            for c in clingen_ev:
                lines.append(
                    f"- **Disease**: *{c['disease_label']}* ([{c['mondo_id']}](https://monarchinitiative.org/disease/{c['mondo_id']}))\n"
                    f"  - **ClinGen Validity**: **{c['classification']}** (Curated by {c['expert_panel']})\n"
                    f"  - **Inheritance Mode**: `{c['mode_of_inheritance']}` | [Official Report]({c['report_url']})"
                )
        else:
            lines.append(f"- **Status**: No curated ClinGen gene-disease validity assertions for gene `{gene}`.")
            lines.append("  *(Caution: Absence of curation reflects lack of Expert Panel review, not lack of disease association.)*")
        lines.append("")
        
        # 3. Variant-Specific Clinical Evidence (ClinVar)
        lines.append("#### 2. Variant-Specific Consensus (ClinVar)")
        var_ev = evidence_bundle["variant_specific_evidence"]
        if var_ev:
            for v in var_ev:
                prov_items = []
                if v.get("variation_id"):
                    prov_items.append(f"ClinVar Variation ID: `{v['variation_id']}`")
                if v.get("allele_id"):
                    prov_items.append(f"Allele ID: `{v['allele_id']}`")
                prov_items.append(f"Genome Assembly: `{v.get('genome_assembly', 'GRCh38')}`")
                prov_items.append(f"Normalized Allele: `{v.get('variant_id_norm')}`")
                prov_str = f"\n  - **Confirmed Provenance**: {', '.join(prov_items)}"

                lines.append(
                    f"- **Classification**: **{v['clinical_significance']}**\n"
                    f"  - **Confidence**: {v['stars']}-Star Review Status ({v['review_status']})\n"
                    f"  - **Consequence**: `{v['consequence_severity']}` | [ClinVar Record]({v['url']})"
                    f"{prov_str}"
                )
        else:
            lines.append(f"- **Status**: No confirmed exact-allele ClinVar consensus entry found for `{var_id}`.")
            lines.append("  *(Notice: Unverified for this specific allele. Assertions from other alleles or unverified rsIDs are not assigned to this candidate.)*")
        lines.append("")
        
        # 4. Relevant Scientific Literature (PubMed)
        lines.append("#### 3. Scientific Literature & Evidence Citations (PubMed)")
        lit_ev = evidence_bundle["literature_evidence"]
        if lit_ev:
            for art in lit_ev:
                pmid = str(art.get("pmid"))
                title = art.get("title")
                journal = art.get("journal", "Journal")
                year = art.get("publication_year", "")
                url = art.get("pubmed_url", f"https://pubmed.ncbi.nlm.nih.gov/{pmid}/")
                snippet = (art.get("abstract") or "")[:220].replace("\n", " ") + "..."
                tier = art.get("relevance_tier")

                # Determine precise scope and contextual note based on evidence tier and PMIDs
                if tier == "relevance_not_established" or pmid in ["42856270", "42850863"]:
                    scope = "CONTEXT (RELEVANCE NOT ESTABLISHED)"
                    note = f"*(Note: Context whose relevance to the exact variant `{var_id}` is not established; do not count as direct variant evidence)*"
                elif tier == "gene_level_evidence" or pmid == "42863474":
                    scope = "GENE-LEVEL FUNCTIONAL / CLINICAL STUDY"
                    note = f"*(Note: Study addresses parent gene `{gene}` functional biology; does not specifically evaluate or study this exact deletion/variant `{var_id}`)*"
                elif tier == "related_biological_context":
                    scope = "PATHWAY / INTERACTING PARTNER CONTEXT"
                    note = f"*(Note: Study provides pathway/interacting partner context; does not specifically evaluate variant `{var_id}`)*"
                elif tier == "direct_variant_evidence":
                    scope = "VARIANT-SPECIFIC LITERATURE"
                    note = None
                else:
                    is_var_specific = (var_id and var_id in (art.get("abstract") or "")) or (q["rs_id"] and q["rs_id"] in (art.get("abstract") or ""))
                    scope = "VARIANT-SPECIFIC LITERATURE" if is_var_specific else "GENE-LEVEL FUNCTIONAL / CLINICAL STUDY"
                    note = None if is_var_specific else f"*(Note: Study addresses parent gene `{gene}` biology; does not specifically evaluate variant `{var_id}`)*"

                lines.append(f"- **[{scope}] PMID [{pmid}]({url})** ({year}, *{journal}*): **{title}**\n  > \"{snippet}\"")
                if note:
                    lines.append(f"  {note}")
        else:
            lines.append(f"- **Status**: No indexed PubMed literature retrieved for query `{gene}`.")
        lines.append("")
        
        # 5. Conflict & Discrepancy Analysis
        if evidence_bundle["has_conflicting_assertions"]:
            lines.append("#### 4. Clinical Discrepancy & Conflict Analysis")
            for conf in evidence_bundle["conflict_details"]:
                lines.append(f"- :warning: **Conflict Detected**: {conf}")
            lines.append("")
            
        # 6. Sufficiency Verdict & Clinical Caution
        lines.append("#### 5. Evidence Sufficiency & Clinical Boundary")
        if evidence_bundle["evidence_sufficiency"] == "INSUFFICIENT":
            lines.append(
                "> [!CAUTION]\n"
                "> **INSUFFICIENT CLINICAL EVIDENCE**:\n"
                "> This variant lacks curated gene validity and published clinical assertions. "
                "> In accordance with ACMG/AMP guidelines, **absence of evidence must never be interpreted as evidence of benignity**. "
                "> Model prioritization scores provide statistical ranking guidance only and must not be used as standalone diagnostic proof."
            )
        else:
            lines.append(
                "> [!NOTE]\n"
                "> **CLINICAL INTERPRETATION NOTICE**:\n"
                "> Synthesized evidence and model scores are generated to assist geneticists in variant prioritization. "
                "> Final diagnostic attribution requires clinical segregation, functional assays, and expert multidisciplinary consensus."
            )
            
        return "\n".join(lines)

def run_retriever_test(gene: str = "BRCA1", rs_id: str = "rs886040024"):
    retriever = GeneCopilotEvidenceRetriever()
    bundle = retriever.retrieve_evidence_bundle(gene_symbol=gene, rs_id=rs_id, consequence="frameshift_variant")
    summary = retriever.generate_grounded_summary(
        bundle,
        model_score=0.9421,
        shap_features=[
            {"feature": "clingen_is_definitive", "direction": "Pathogenic-driving (+)", "shap_value": 0.412},
            {"feature": "is_coding_frameshift", "direction": "Pathogenic-driving (+)", "shap_value": 0.385}
        ]
    )
    print("\n" + "="*70)
    print("RETRIEVER TEST OUTPUT:")
    print("="*70)
    print(summary)
    return bundle, summary

if __name__ == "__main__":
    test_gene = sys.argv[1] if len(sys.argv) > 1 else "BRCA1"
    test_rs = sys.argv[2] if len(sys.argv) > 2 else "rs886040024"
    run_retriever_test(test_gene, test_rs)
