#!/usr/bin/env python3
"""
scripts/generate_academic_deliverables.py
-----------------------------------------
Generates the comprehensive academic research report (.docx) and presentation slide deck (.pptx)
for GeneCopilot AI based on empirical data, model metrics, and system evaluations.
"""

import os
import sys
from docx import Document
from docx.shared import Inches, Pt, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT, WD_ALIGN_VERTICAL
from docx.oxml import parse_xml, OxmlElement
from docx.oxml.ns import nsdecls, qn

import pptx
from pptx import Presentation
from pptx.util import Inches as PptInches, Pt as PptPt
from pptx.dml.color import RGBColor as PptRGBColor
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.enum.shapes import MSO_SHAPE

def set_cell_background(cell, fill_hex):
    tcPr = cell._tc.get_or_add_tcPr()
    shd = parse_xml(f'<w:shd {nsdecls("w")} w:fill="{fill_hex}"/>')
    tcPr.append(shd)

def set_cell_margins(cell, top=100, bottom=100, left=150, right=150):
    tcPr = cell._tc.get_or_add_tcPr()
    tcMar = parse_xml(f'<w:tcMar {nsdecls("w")}><w:top w:w="{top}" w:type="dxa"/><w:bottom w:w="{bottom}" w:type="dxa"/><w:left w:w="{left}" w:type="dxa"/><w:right w:w="{right}" w:type="dxa"/></w:tcMar>')
    tcPr.append(tcMar)

def create_research_report_docx(output_path="docs/GeneCopilot_AI_Research_Report.docx"):
    print(f"Generating Research Report: {output_path}...")
    doc = Document()
    
    # Page setup - 1 inch margins
    sections = doc.sections
    for section in sections:
        section.top_margin = Inches(1.0)
        section.bottom_margin = Inches(1.0)
        section.left_margin = Inches(1.0)
        section.right_margin = Inches(1.0)
        
    # Styles
    style_normal = doc.styles['Normal']
    font = style_normal.font
    font.name = 'Calibri'
    font.size = Pt(11)
    font.color.rgb = RGBColor(30, 41, 59) # Slate 800
    
    # Color palette
    NAVY = RGBColor(30, 58, 138)       # #1E3A8A
    SLATE = RGBColor(71, 85, 105)      # #475569
    DARK = RGBColor(15, 23, 42)        # #0F172A
    EMERALD = RGBColor(5, 150, 105)    # #059669
    
    def add_title(text):
        p = doc.add_paragraph()
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p.paragraph_format.space_before = Pt(18)
        p.paragraph_format.space_after = Pt(6)
        run = p.add_run(text)
        run.font.name = 'Calibri'
        run.font.size = Pt(24)
        run.bold = True
        run.font.color.rgb = NAVY
        return p

    def add_subtitle(text):
        p = doc.add_paragraph()
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p.paragraph_format.space_after = Pt(18)
        run = p.add_run(text)
        run.font.name = 'Calibri'
        run.font.size = Pt(13)
        run.italic = True
        run.font.color.rgb = SLATE
        return p

    def add_h1(text):
        p = doc.add_paragraph()
        p.paragraph_format.space_before = Pt(18)
        p.paragraph_format.space_after = Pt(6)
        p.paragraph_format.keep_with_next = True
        run = p.add_run(text)
        run.font.name = 'Calibri'
        run.font.size = Pt(16)
        run.bold = True
        run.font.color.rgb = NAVY
        return p

    def add_h2(text):
        p = doc.add_paragraph()
        p.paragraph_format.space_before = Pt(12)
        p.paragraph_format.space_after = Pt(4)
        p.paragraph_format.keep_with_next = True
        run = p.add_run(text)
        run.font.name = 'Calibri'
        run.font.size = Pt(13)
        run.bold = True
        run.font.color.rgb = SLATE
        return p

    def add_h3(text):
        p = doc.add_paragraph()
        p.paragraph_format.space_before = Pt(8)
        p.paragraph_format.space_after = Pt(2)
        p.paragraph_format.keep_with_next = True
        run = p.add_run(text)
        run.font.name = 'Calibri'
        run.font.size = Pt(11.5)
        run.bold = True
        run.font.color.rgb = DARK
        return p

    def add_p(text, bold_prefix=None, space_after=6):
        p = doc.add_paragraph()
        p.paragraph_format.space_after = Pt(space_after)
        p.paragraph_format.line_spacing = 1.15
        if bold_prefix:
            r_prefix = p.add_run(bold_prefix)
            r_prefix.bold = True
            r_prefix.font.color.rgb = DARK
        r_text = p.add_run(text)
        r_text.font.color.rgb = DARK
        return p

    def add_callout(text, prefix="RESEARCH USE DISCLAIMER: "):
        table = doc.add_table(rows=1, cols=1)
        table.alignment = WD_TABLE_ALIGNMENT.CENTER
        cell = table.cell(0, 0)
        cell.width = Inches(6.5)
        set_cell_background(cell, "FEF3C7") # Warm Amber light
        set_cell_margins(cell, top=140, bottom=140, left=200, right=200)
        p = cell.paragraphs[0]
        p.paragraph_format.space_after = Pt(0)
        p.paragraph_format.line_spacing = 1.15
        r_pre = p.add_run(prefix)
        r_pre.bold = True
        r_pre.font.color.rgb = RGBColor(180, 83, 9)
        r_txt = p.add_run(text)
        r_txt.font.color.rgb = RGBColor(146, 64, 14)
        doc.add_paragraph().paragraph_format.space_after = Pt(6)

    def style_table(table, header_bg="1E3A8A"):
        table.alignment = WD_TABLE_ALIGNMENT.CENTER
        for i, row in enumerate(table.rows):
            trPr = row._tr.get_or_add_trPr()
            trPr.append(parse_xml(f'<w:cantSplit {nsdecls("w")}/>'))
            for cell in row.cells:
                cell.vertical_alignment = WD_ALIGN_VERTICAL.CENTER
                set_cell_margins(cell, top=100, bottom=100, left=140, right=140)
                if i == 0:
                    set_cell_background(cell, header_bg)
                    for p in cell.paragraphs:
                        p.paragraph_format.space_after = Pt(0)
                        for r in p.runs:
                            r.bold = True
                            r.font.color.rgb = RGBColor(255, 255, 255)
                else:
                    bg = "F8FAFC" if i % 2 == 1 else "FFFFFF"
                    set_cell_background(cell, bg)
                    for p in cell.paragraphs:
                        p.paragraph_format.space_after = Pt(0)
                        for r in p.runs:
                            r.font.color.rgb = DARK

    # ==========================
    # TITLE & METADATA
    # ==========================
    add_title("GeneCopilot AI: An Explainable AI and Retrieval-Augmented Generation Framework for Genomic Variant Prioritization and Evidence-Grounded Interpretation")
    add_subtitle("Final Academic Research Report — Undergraduate Capstone Project in Clinical Bioinformatics & DNA Sequencing")
    
    meta_p = doc.add_paragraph()
    meta_p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    meta_p.paragraph_format.space_after = Pt(18)
    r = meta_p.add_run("Department of Computer Science & Engineering / Biomedical Informatics\nAmrita Vishwa Vidyapeetham\nAcademic Year: 2026 | Date: October 14, 2026")
    r.font.size = Pt(10)
    r.font.color.rgb = SLATE

    add_callout(
        "GeneCopilot AI is an investigational decision-support research system designed for in silico candidate ranking. "
        "The model prioritization score (0.0 to 1.0) is a relative mathematical ranking indicator derived from gradient-boosted decision trees "
        "and SHAP game-theoretic attributions. It does not represent a calibrated clinical probability of pathogenicity or a medical diagnosis. "
        "All genomic findings must be independently validated by certified clinical geneticists and diagnostic laboratories in accordance with ACMG/AMP clinical guidelines."
    )

    # ==========================
    # 1. ABSTRACT
    # ==========================
    add_h1("1. Abstract")
    add_p(
        "Next-Generation Sequencing (NGS) and Whole-Exome Sequencing (WES) routinely identify tens of thousands of genomic variants "
        "per patient, creating an unsustainable manual curation bottleneck for clinical geneticists seeking to pinpoint causal mutations in rare genetic diseases. "
        "Existing machine learning variant effect predictors frequently suffer from gene-level data leakage, uninterpretable black-box outputs, "
        "ad hoc zero-imputation of missing annotations, and a total disconnect from curated clinical knowledge bases. In response, Large Language Models (LLMs) "
        "have been proposed for variant synthesis, but they routinely fabricate citations (hallucination) and confuse gene-disease associations with variant-level pathogenicity. "
        "Here, we present GeneCopilot AI, a full-stack, clinically disciplined computational framework that couples leakage-free gradient-boosted decision trees "
        "with exact game-theoretic TreeExplainer SHAP local attributions and a Two-Tier Retrieval-Augmented Generation (RAG) architecture. "
        "Trained on a balanced panel of 10,000 ClinVar GRCh38 variants and evaluated under strict gene-held-out cross-validation (530 completely isolated genes; N = 2,168 test variants), "
        "the primary XGBoost model achieves an ROC-AUC of 0.7941, PR-AUC of 0.8360, accuracy of 71.82%, sensitivity of 73.80%, and F1-score of 0.7421, "
        "demonstrating genuine generalization to novel disease genes without domain leakage. In a synthetic diagnostic candidate ranking simulation across 50 patient cases "
        "(1 causal pathogenic variant spiked among 19 benign background variants), the model achieves Recall@1 of 44.0%, Recall@5 of 74.0%, Recall@10 of 86.0%, and a Median Rank of #2. "
        "The system enforces strict reference assembly validation (GRCh38 only), multiallelic splitting, canonical base checking, allele-specific rsID validation, "
        "and a 5-state genomic annotation engine that preserves genuine nulls without fabrication. A real local LLM engine (Ollama: Gemma-3-4B, Qwen-Coder-3B, DeepSeek-R1-7B) "
        "synthesizes grounded interpretations citing 3,705 ClinGen curations, 10,000 ClinVar records, and authentic PubMed literature, protected by prompt fencing, "
        "deterministic clinical conflict analysis, and automated post-generation citation auditing (100% test detection rate). "
        "Software reliability is confirmed through 10 automated regression tests, 69 backend pytest tests (100% pass), and live Google Chrome DevTools Protocol browser automation."
    )

    # ==========================
    # 2. INTRODUCTION & PROBLEM STATEMENT
    # ==========================
    add_h1("2. Introduction and Problem Statement")
    add_p(
        "The rapid democratization of high-throughput Next-Generation Sequencing (NGS) has revolutionized the diagnosis of rare Mendelian disorders, "
        "pediatric neurodevelopmental syndromes, and hereditary cancer predispositions. A standard Whole-Exome Sequencing (WES) pipeline identifies between 20,000 "
        "and 50,000 single nucleotide variants (SNVs) and small insertions/deletions (indels) per individual, while Whole-Genome Sequencing (WGS) yields over 4 to 5 million variants. "
        "Despite automated filtering against common population polymorphisms, a diagnostic exome typically leaves 200 to 500 candidate variants that require manual clinical evaluation."
    )
    add_p(
        "Clinical variant classification governed by the American College of Medical Genetics and Genomics and the Association for Molecular Pathology (ACMG/AMP) guidelines "
        "is a labor-intensive, multi-step process. A board-certified molecular geneticist must synthesize evolutionary conservation scores, population allele frequencies, "
        "functional biochemical literature, and clinical submission databases. Manual curation of a single candidate variant frequently requires 30 to 90 minutes. "
        "This curation bottleneck severely limits clinical diagnostic throughput, prolongs the distressing 'diagnostic odyssey' for patients, and inflates healthcare expenditures."
    )
    add_p(
        "Computational variant effect predictors (e.g., SIFT, PolyPhen-2, CADD, REVEL) were developed to prioritize deleterious variants automatically. "
        "However, existing tools present several critical scientific and engineering failure modes in real-world clinical deployment:"
    )
    add_p("Most machine learning models partition training and testing data at the variant level without considering gene membership. Variants residing within the same gene share identical protein structural domains, mutational constraints, and clinical phenotypes. When a model is trained on some variants in BRCA1 and tested on other variants in BRCA1, it achieves artificially inflated accuracy through gene memorization rather than learning generalizable principles of pathogenicity. Such models degrade sharply when presented with mutations in newly discovered disease genes.", bold_prefix="1. Gene-Level Data Leakage: ")
    add_p("Existing pipelines frequently replace missing in silico scores or absent population frequencies with zero (0.0). In population genetics, a missing gnomAD allele frequency typically signifies an ultra-rare or private mutation of heightened clinical suspicion, whereas an allele frequency of 0.0 is computationally identical to missingness if zero-imputed. Similarly, SIFT and PolyPhen-2 evaluate single amino-acid substitutions and are biologically undefined for frameshifts and indels. Fabricating numerical zeros distorts feature space and misguides downstream classifiers.", bold_prefix="2. Pathological Zero-Imputation of Missing Annotations: ")
    add_p("Complex ensemble models and deep neural networks output opaque risk probabilities without biologically meaningful explanations. A clinician cannot determine whether a high score was driven by high sequence conservation, a definitive ClinGen gene-disease curation, or a sequence artifact.", bold_prefix="3. The Explainability Deficit (Black-Box AI): ")
    add_p("When clinicians attempt to leverage commercial Large Language Models (LLMs) to synthesize genomic literature, generative models routinely fabricate authentic-sounding PubMed IDs (PMIDs), author names, and clinical trial outcomes. Crucially, LLMs frequently confuse gene-level disease validity (e.g., 'BRCA1 is definitively associated with breast cancer') with variant-level pathogenicity ('this specific BRCA1 variant causes cancer').", bold_prefix="4. Citation Hallucination and Evidence Conflation in Generative AI: ")

    # ==========================
    # 3. RESEARCH OBJECTIVES & CONTRIBUTIONS
    # ==========================
    add_h1("3. Research Objectives and Key Contributions")
    add_p("To resolve these critical gaps, GeneCopilot AI was designed and developed around six core research objectives:")
    add_p("Develop an automated, high-throughput pipeline capable of validating, decomposing, and annotating patient VCF files against the GRCh38 human reference genome while preserving authentic missing values.", bold_prefix="Objective 1: ")
    add_p("Train and evaluate gradient-boosted decision trees under strict gene-held-out cross-validation to guarantee zero-leakage generalization to novel disease genes.", bold_prefix="Objective 2: ")
    add_p("Compute exact, mathematically additive local feature attributions using TreeExplainer SHAP, providing transparent explanations framed in neutral statistical language.", bold_prefix="Objective 3: ")
    add_p("Implement a Two-Tier Retrieval-Augmented Generation (RAG) architecture that strictly segregates gene-level disease curations from variant-level submissions and authentic scientific literature.", bold_prefix="Objective 4: ")
    add_p("Integrate a production-quality local LLM inference engine (Ollama) with prompt fencing, deterministic conflict analysis, and automated post-generation citation auditing.", bold_prefix="Objective 5: ")
    add_p("Deliver a full-stack, responsive web application backed by an exhaustive automated regression suite (10/10 regression tests, 69/69 backend unit/integration tests) and headless browser verification.", bold_prefix="Objective 6: ")
    
    add_p("Key Technical and Scientific Contributions of this Project:", bold_prefix="Summary of Contributions: ")
    add_p("Demonstrated that evaluating on a gene-held-out test split (N = 2,168 variants across 530 genes) provides an honest, leakage-free benchmark (ROC-AUC: 0.7941, PR-AUC: 0.8360) compared to artificially inflated variant-disjoint splits.", bold_prefix="• Leakage-Free Generalization: ")
    add_p("Verified that TreeExplainer SHAP values satisfy the exact log-odds additivity condition with zero numerical discrepancy vs model predict_proba, eliminating uncalibrated attribution errors.", bold_prefix="• Mathematical Attribution Exactness: ")
    add_p("Designed a 5-state annotation engine (available, not_applicable, not_found, lookup_failed, not_retrieved) that explicitly explains why SIFT/PolyPhen do not apply to non-missense variants and preserves true nulls.", bold_prefix="• Biological Annotation Discipline: ")
    add_p("Eliminated all mock LLM fallback code in favor of a local, privacy-preserving Ollama engine with dynamic model discovery and live generation probes.", bold_prefix="• Real Local Generative AI: ")
    add_p("Built an automated citation auditor that extracts cited PMIDs and MONDO codes, achieving 100% detection of hallucinated citations in benchmark testing.", bold_prefix="• Citation Verification Safeguard: ")

    # ==========================
    # 4. LITERATURE REVIEW & RESEARCH GAP
    # ==========================
    add_h1("4. Literature Review and Research Gap")
    add_p(
        "Variant interpretation methodology has evolved significantly over the past decade. Richards et al. (2015) established the foundational ACMG/AMP "
        "28-criterion framework for classifying sequence variants into five categories: Pathogenic, Likely Pathogenic, Variant of Uncertain Significance (VUS), "
        "Likely Benign, and Benign. While standardizing nomenclature, manual ACMG/AMP implementation remains subjective, resulting in inter-laboratory discordance rates exceeding 15%."
    )
    add_p(
        "Public repositories have attempted to aggregate clinical consensus. The ClinVar database (Landrum et al., 2018; 2020) provides an open archive of variant interpretations "
        "submitted by clinical testing laboratories, research groups, and expert panels. However, ClinVar contains widespread submission discordance, where conflicting assertions "
        "(e.g., Pathogenic vs Benign) exist for the same genomic physical allele. To structure gene-disease validity, the Clinical Genome Resource (ClinGen) Consortium "
        "(Rehm et al., 2015) introduced semi-quantitative curations evaluating whether variation in a given gene is causally linked to specific disease entities (Definitive, Strong, Moderate, Disputed)."
    )
    add_p(
        "In computational variant effect prediction, early algorithms like SIFT (Ng & Henikoff, 2003) and PolyPhen-2 (Adzhubei et al., 2010) utilized sequence homology "
        "and physical properties of amino acids, but were restricted exclusively to non-synonymous single nucleotide substitutions. "
        "Ensemble frameworks such as CADD (Rentzsch et al., 2019) and REVEL (Ioannidis et al., 2016) integrated scores across multiple tools. "
        "However, as highlighted by Grimm et al. (2015), nearly all published in silico predictors suffer from severe circularity and data leakage: "
        "models evaluate variants from the same genes present in training sets, resulting in high apparent performance that collapses on truly novel loci."
    )
    add_p(
        "In artificial intelligence, Lundberg and Lee (2017) formulated SHAP (SHapley Additive exPlanations), demonstrating that Shapley values from cooperative game theory "
        "provide the unique class of additive feature attributions satisfying local accuracy, missingness, and consistency. "
        "Chen and Guestrin (2016) introduced XGBoost, establishing gradient boosting as the state-of-the-art paradigm for tabular biomedical feature classification."
    )
    add_p(
        "Recently, Retrieval-Augmented Generation (Lewis et al., 2020) emerged to ground generative language models in external authoritative corpora. "
        "However, existing medical LLM implementations lack domain-specific taxonomic boundaries: they treat high-level gene validity as equivalent to variant pathogenicity, "
        "and fail to audit cited bibliographical identifiers against retrieved evidence."
    )

    # Literature Table
    add_h2("Summary of Prior Work and GeneCopilot AI Enhancements")
    lit_table = doc.add_table(rows=5, cols=4)
    headers = ["Domain / Prior Work", "Representative Tools", "Critical Shortcomings / Gaps", "GeneCopilot AI Innovation"]
    for j, h in enumerate(headers):
        lit_table.cell(0, j).paragraphs[0].add_run(h)
    
    lit_rows = [
        ("Machine Learning Predictors", "SIFT, PolyPhen-2, CADD, REVEL", "Gene-level data leakage; zero-imputation of null annotations; non-coding failure.", "Strict gene-held-out split (530 genes); 5-state null preservation; exact XGBoost."),
        ("Explainable AI (XAI)", "Feature importance, LIME, DeepLIFT", "Heuristic approximations; unverified additivity; causal misattribution in prose.", "Exact TreeExplainer SHAP additivity verified with 0 error; neutral non-causal phrasing."),
        ("Clinical Evidence Aggregation", "ClinVar, ClinGen, Mastermind", "Collapsing conflicting submissions into majority vote; gene/variant conflation.", "Two-tier RAG (ClinGen Tier 1 vs ClinVar Tier 2); deterministic conflict taxonomy."),
        ("Generative Clinical NLP", "ChatGPT, Med-PaLM, BioGPT", "Fabricated PMIDs (hallucination); prompt injection; lack of offline privacy.", "Real local Ollama engine; prompt fencing; automated regex citation auditing.")
    ]
    for i, row in enumerate(lit_rows):
        for j, val in enumerate(row):
            lit_table.cell(i+1, j).paragraphs[0].add_run(val)
    style_table(lit_table)
    doc.add_paragraph().paragraph_format.space_after = Pt(6)

    # ==========================
    # 5. SYSTEM ARCHITECTURE
    # ==========================
    add_h1("5. System Architecture")
    add_p(
        "GeneCopilot AI is built as a modular, decoupled full-stack architecture comprising a high-performance Next.js 14 frontend, "
        "an asynchronous FastAPI backend, a persistent SQLite database, a machine learning inference engine, and a local Ollama LLM provider:"
    )
    add_p("Developed with Next.js 14 App Router, TypeScript, and Tailwind CSS. Provides an intuitive Cohort Dashboard, a GRCh38 VCF Upload portal with client-side header pre-validation, a ranked variant table with consequence badges and priority scores, an interactive SHAP Attribution Drawer, an Explanation Panel, and an Analysis Chat slide-over assistant.", bold_prefix="1. Presentation Tier (Frontend): ")
    add_p("FastAPI (Python 3.12) implementing modular REST routers (/api/health, /api/analyses, /api/variants, /api/evidence, /api/reports, /api/llm, /api/chat). Asynchronous background execution is handled via ThreadPoolExecutor to prevent blocking the HTTP event loop during heavy VCF parsing.", bold_prefix="2. Application & API Tier (Backend): ")
    add_p("SQLite database located at data/genecopilot.db, initialized via FastAPI lifespan context manager. Stores analysis metadata, execution timestamps, variant counts, and chat session histories. Completed run outputs (ranked JSON, CSV, HTML reports) are isolated in dedicated directories under data/analyses/<run_id>/.", bold_prefix="3. Persistence Tier (Storage): ")
    add_p("Loads scikit-learn ColumnTransformer preprocessor and pre-trained XGBoost model. Computes 14 sequence and clinical features, executes inference, and generates local TreeExplainer SHAP values.", bold_prefix="4. Machine Learning & XAI Tier: ")
    add_p("Retrieves evidence from normalized ClinGen curations (3,705 entries), ClinVar candidate cache (10,000 entries), and authentic PubMed articles via NCBI E-utilities / local cache.", bold_prefix="5. Two-Tier Evidence Retrieval (RAG): ")
    add_p("Connects to local Ollama HTTP server (http://127.0.0.1:11434). Dynamically discovers installed models (/api/tags), executes live generation probes (/api/llm/probe), and enforces citation auditing.", bold_prefix="6. Generative AI Engine (Local Ollama): ")

    # ==========================
    # 6. DATASET & FEATURE ENGINEERING
    # ==========================
    add_h1("6. Dataset and Feature Engineering")
    add_p(
        "The training candidate dataset was derived from the National Center for Biotechnology Information (NCBI) ClinVar database "
        "(variant_summary.txt.gz, GRCh38). Raw data was filtered for high-confidence clinical assertions (Review Status >= 2 gold stars: "
        "'criteria provided, multiple submitters, no conflicts' or 'reviewed by expert panel'). "
        "A balanced panel of 10,000 variants was assembled, comprising 5,000 Pathogenic / Likely Pathogenic variants (Class 1) and 5,000 Benign / Likely Benign variants (Class 0)."
    )
    add_p("Features engineered for the machine learning model span 14 sequence, conservation, and clinical validity attributes:")

    feat_table = doc.add_table(rows=15, cols=4)
    feat_headers = ["Feature Name", "Type", "Biological / Clinical Description", "Missingness Handling"]
    for j, h in enumerate(feat_headers):
        feat_table.cell(0, j).paragraphs[0].add_run(h)
    
    feats = [
        ("ref_len", "Numerical", "Length of the reference genomic allele (base pairs).", "Complete (0% missing)"),
        ("alt_len", "Numerical", "Length of the alternate genomic allele (base pairs).", "Complete (0% missing)"),
        ("indel_length_delta", "Numerical", "Net length difference (alt_len - ref_len). Negative for deletions, positive for insertions.", "Complete (0% missing)"),
        ("is_snv", "Numerical (Binary)", "Indicator flag (1 if ref_len==1 and alt_len==1, else 0).", "Complete (0% missing)"),
        ("gc_content_ref", "Numerical", "GC nucleotide fraction in reference allele sequence.", "Complete (0% missing)"),
        ("is_coding_frameshift", "Numerical (Binary)", "Indicates whether variant causes an open reading frame shift in coding sequence.", "Complete (0% missing)"),
        ("is_inframe_indel", "Numerical (Binary)", "Indicates in-frame insertion or deletion (indel_length_delta % 3 == 0).", "Complete (0% missing)"),
        ("clingen_is_definitive", "Numerical (Binary)", "1 if gene has ClinGen Definitive disease validity, else 0.", "Complete (0% missing)"),
        ("sift_score", "Numerical", "SIFT in silico tolerance score (0.0 to 1.0; <=0.05 deleterious).", "Preserved NaN (Median imputed in pipeline; null flagged)"),
        ("polyphen_score", "Numerical", "PolyPhen-2 damage probability (0.0 to 1.0; >=0.902 probably damaging).", "Preserved NaN (Median imputed in pipeline; null flagged)"),
        ("gnomad_af", "Numerical", "gnomAD global population allele frequency.", "Preserved NaN (Median imputed in pipeline; null flagged)"),
        ("transition_transversion", "Categorical", "Point mutation category: TRANSITION (A<->G, C<->T), TRANSVERSION, or NON_SNV.", "One-Hot Encoded (SimpleImputer: 'MISSING')"),
        ("variant_type", "Categorical", "Genomic mutation type: SNV, Insertion, Deletion, Indel, Duplication.", "One-Hot Encoded (SimpleImputer: 'MISSING')"),
        ("clingen_moi", "Categorical", "ClinGen curated Mode of Inheritance: AD, AR, XL, Semidominant, Uncurated.", "One-Hot Encoded (SimpleImputer: 'MISSING')")
    ]
    for i, row in enumerate(feats):
        for j, val in enumerate(row):
            feat_table.cell(i+1, j).paragraphs[0].add_run(val)
    style_table(feat_table)
    doc.add_paragraph().paragraph_format.space_after = Pt(6)

    # ==========================
    # 7. VCF PROCESSING & GENOMIC ANNOTATION
    # ==========================
    add_h1("7. VCF Processing and Genomic Annotation")
    add_p(
        "Patient VCF ingestion is governed by strict quality control and structural normalization steps executed in scripts/vcf_inference_pipeline.py:"
    )
    add_p("The pipeline scans VCF header lines for ##reference and ##assembly declarations. Files mapped to GRCh37 or hg19 are immediately rejected with an explicit HTTP 400 error. The user is instructed to lift over coordinates to GRCh38 before submission.", bold_prefix="1. Reference Assembly Enforcement: ")
    add_p("Multiallelic loci (e.g., POS 123621783, REF G, ALT A,C) are parsed and split into distinct biallelic records (G>A and G>C), preserving position and source metadata.", bold_prefix="2. Multiallelic Decomposition: ")
    add_p("Reference alleles are audited against canonical IUPAC nucleotide bases (A, C, G, T, N). Non-canonical characters (e.g. 'X') are flagged with warnings.", bold_prefix="3. Reference Allele Validation: ")
    add_p("To prevent false identifier propagation across multiallelic decompositions, rsid_verification_service.py verifies candidate rsIDs against dbSNP/NCBI using assembly, chromosome, position, REF, and ALT. If an rsID matches only one allele (e.g. G>A matches rs123, but G>C does not), the confirmed rsID is assigned exclusively to the matching allele, while the alternate allele preserves the source ID separately as unverified.", bold_prefix="4. Allele-Specific rsID Verification: ")
    add_p("SIFT, PolyPhen, and gnomAD annotations are managed across 5 canonical states: 'available' (verified score with source), 'not_applicable' (non-missense variants such as frameshifts where substitution algorithms do not apply), 'not_found' (unobserved in gnomAD reference cohort), 'lookup_failed' (network or API timeout), and 'not_retrieved'. True nulls are strictly preserved in raw feature payloads without zero-imputation.", bold_prefix="5. Five-State Genomic Annotation Engine: ")

    # ==========================
    # 8. XGBOOST TRAINING & GENE-HELD-OUT EVALUATION
    # ==========================
    add_h1("8. XGBoost Training and Gene-Held-Out Evaluation")
    add_p(
        "To evaluate model generalization without data leakage, the 10,000 candidate dataset was partitioned into two distinct evaluation splits:"
    )
    add_p("Stratified 80/20 train/test split. While variant coordinates are disjoint (0 variant overlap), 811 genes have different variants appearing in both train and test partitions, resulting in intra-gene domain leakage.", bold_prefix="Split 1 (Variant-Disjoint): ")
    add_p("Group-level partition using gene_symbol as grouping key. All variants belonging to a given gene reside strictly and exclusively in the train split OR the test split. Exactly 530 unique genes (2,168 variants: 1,191 pathogenic, 977 benign) were completely held out from training, guaranteeing zero gene overlap.", bold_prefix="Split 2 (Gene-Held-Out - Primary Evaluation): ")
    
    add_p("Evaluation Results across Machine Learning Architectures (Gene-Held-Out Split, N = 2,168):", bold_prefix="Quantitative Comparison: ")

    res_table = doc.add_table(rows=4, cols=8)
    res_headers = ["Architecture", "ROC-AUC", "PR-AUC", "Accuracy", "Precision", "Recall", "Specificity", "F1-Score"]
    for j, h in enumerate(res_headers):
        res_table.cell(0, j).paragraphs[0].add_run(h)
        
    models_res = [
        ("Logistic Regression", "0.7948", "0.8312", "0.7122", "0.8039", "0.6297", "0.8127", "0.7062"),
        ("Random Forest", "0.7927", "0.8289", "0.7168", "0.8066", "0.6373", "0.8137", "0.7120"),
        ("XGBoost (Selected)", "0.7941", "0.8360", "0.7182", "0.7462", "0.7380", "0.6940", "0.7421")
    ]
    for i, row in enumerate(models_res):
        for j, val in enumerate(row):
            res_table.cell(i+1, j).paragraphs[0].add_run(val)
    style_table(res_table)
    doc.add_paragraph().paragraph_format.space_after = Pt(6)

    add_p(
        "XGBoost was selected as the operational model because it achieved the highest sensitivity (73.80%), highest PR-AUC (0.8360), "
        "and highest F1-score (0.7421) on the gene-held-out test set. In clinical genetics, sensitivity (Recall) is paramount: "
        "missing an actionable pathogenic variant in an undiagnosed patient carries catastrophic diagnostic consequences."
    )
    add_p("Confusion Matrix for XGBoost on Gene-Held-Out Test Set (N = 2,168): True Negatives (TN): 678, False Positives (FP): 299, False Negatives (FN): 312, True Positives (TP): 879.")

    # ==========================
    # 9. SHAP EXPLAINABILITY
    # ==========================
    add_h1("9. SHAP Explainability")
    add_p(
        "To eliminate black-box opacity, GeneCopilot AI integrates TreeExplainer SHAP (Lundberg & Lee, 2017). "
        "For tree ensembles, TreeExplainer computes exact Shapley values in polynomial time, satisfying the efficiency axiom:"
    )
    add_p("log( P(Pathogenic) / (1 - P(Pathogenic)) ) = E[f(x)] + SUM( phi_i )", bold_prefix="Log-Odds Additivity: ")
    add_p("P(Pathogenic) = 1 / ( 1 + exp( -(E[f(x)] + SUM( phi_i )) ) )", bold_prefix="Probability Formulation: ")
    add_p(
        "In regression testing (scripts/run_regression_tests.py, Test 7), the additivity condition was verified with zero numerical discrepancy (0.000000) "
        "between the sigmoid of the summed SHAP contributions and model predict_proba. "
        "Global feature importance ranking revealed num__is_snv (mean |phi| = 0.7905) and num__clingen_is_definitive (mean |phi| = 0.3567) as primary contributors."
    )
    add_p(
        "Scientific Neutrality Enforcement: To prevent unwarranted claims of biological causation, generated SHAP explanations are strictly framed in neutral statistical terms: "
        "'For this prediction, the non-SNV feature contributes positively to the model output. This reflects a learned association in the training data and is not evidence of biological causality.'"
    )

    # ==========================
    # 10. EVIDENCE RETRIEVAL & SOURCE PROVENANCE
    # ==========================
    add_h1("10. Evidence Retrieval and Source Provenance")
    add_p(
        "The Two-Tier RAG architecture strictly segregates evidence levels to prevent categorical conflation:"
    )
    add_p("ClinGen gene-disease validity curations (3,705 records). Evaluates whether a gene is causally linked to disease (Definitive, Strong, Moderate, Disputed). The system explicitly instructs the model that gene validity does NOT prove variant pathogenicity.", bold_prefix="Tier 1 (Gene-Level Validity): ")
    add_p("ClinVar curated variant assertions (10,000 records) with review status (0 to 4 gold stars) and submitter counts.", bold_prefix="Tier 2A (Variant-Specific Consensus): ")
    add_p("Authentic peer-reviewed scientific literature retrieved via NCBI E-utilities Entrez API and local cache (e.g. PMID: 42863474, Lyra et al., 2026, Am J Hum Genet; PMID: 42764193, Praneeth, 2026, Eur J Haematol).", bold_prefix="Tier 2B (PubMed Scientific Literature): ")
    add_p(
        "Evidence sufficiency is deterministically categorized as SUFFICIENT (both Tier 1 and Tier 2 present with >=1 star), "
        "PARTIAL (gene or variant evidence available, but not both), or INSUFFICIENT (uncurated locus). "
        "Median retrieval latency across local caches is under 15 milliseconds."
    )

    # ==========================
    # 11. LLM-GROUNDED EXPLANATIONS & CHAT
    # ==========================
    add_h1("11. LLM-Grounded Explanations and Evidence Chat")
    add_p(
        "Commercial API dependencies and mock templates have been completely eliminated. GeneCopilot AI uses a local Ollama daemon (http://127.0.0.1:11434) "
        "supporting lightweight, high-accuracy biomedical synthesis models (Gemma-3-4B, Qwen-Coder-3B, DeepSeek-R1-7B). "
        "Key safeguards include:"
    )
    add_p("External literature abstracts and user queries are wrapped within strict delimiter boundaries (<<<BEGIN UNTRUSTED...>>>), preventing prompt injection from overriding clinical safety instructions.", bold_prefix="1. Prompt Fencing: ")
    add_p("The system displays ClinVar Variation ID (e.g. 266248), Allele ID (261849), assembly GRCh38, and normalized allele only when confirmed by source records.", bold_prefix="2. Explicit ClinVar Provenance: ")
    add_p("Mutational events are derived directly from alleles (e.g. 17-43093215-TAC-T is derived as a 2 bp deletion of 'AC', not a substitution).", bold_prefix="3. Derived Sequence Changes: ")
    add_p("post-generation LLMService.validate_citations() scans generated text for citation tokens (PMID:XXXX, MONDO:XXXX) and verifies existence in the retrieved context bundle. In evaluation across 30 synthetic samples, 100% of hallucinated citations were detected.", bold_prefix="4. Citation Auditing: ")
    add_p("The Analysis Chat Drawer allows interactive multi-turn exploration scoped strictly to (run_id, variant_id) with session isolation.", bold_prefix="5. Analysis-Scoped Chat: ")

    # ==========================
    # 12. CONFLICT DETECTION
    # ==========================
    add_h1("12. Conflict Detection")
    add_p(
        "To prevent collapsing conflicting submitter assertions into a misleading consensus, ConflictAnalysisService categorizes clinical discordance into deterministic classes:"
    )
    add_p("Pathogenic / Likely Pathogenic vs Benign / Likely Benign. Output recommendation: 'High clinical ambiguity. Requires comprehensive multi-disciplinary team (MDT) and manual ACMG/AMP criteria reassessment.'", bold_prefix="• MAJOR_DISCORDANCE (High Severity): ")
    add_p("Pathogenic / Benign vs Uncertain Significance (VUS). Output recommendation: 'Review submitter criteria and assertion dates to assess whether newer submissions update historical classifications.'", bold_prefix="• VUS_DISCORDANCE (Moderate Severity): ")
    add_p("Explicitly flagged conflicting interpretations in ClinVar metadata.", bold_prefix="• SUBMISSION_DISCORDANCE (Moderate Severity): ")
    add_p("Unanimous concordant assertions.", bold_prefix="• CONSENSUS_REACHED (No Conflict): ")
    add_p("Uncurated locus with zero submitters.", bold_prefix="• NOT_DETERMINED (No Conflict): ")
    add_p(
        "Single-Record Guard: When only one aggregated ClinVar record exists, the system avoids declaring 'no conflict' and reports: "
        "'A Pathogenic / Likely Pathogenic consensus is reported in the available aggregated ClinVar record. The available records are insufficient to independently establish whether conflicting variant-level submissions exist.' "
        "Rule verification across 60 synthetic profiles confirmed 100% precision and recall."
    )

    # ==========================
    # 13. SOFTWARE TESTING & INTEGRATION
    # ==========================
    add_h1("13. Software Testing and Integration Validation")
    add_p("The repository enforces a rigorous, multi-tiered testing strategy:")
    add_p("scripts/run_regression_tests.py audits 10 fundamental scientific properties: GRCh38 VCF parsing, GRCh37 rejection, multiallelic splitting, canonical base checking, null preservation in parquet, 14-feature schema alignment, exact SHAP additivity, RAG taxonomy separation, PubMed provenance, and deterministic inference. Passed: 10/10 (100%).", bold_prefix="1. Automated Scientific Regression Suite: ")
    add_p("backend/tests/ covers 69 unit and integration tests across 7 test files: test_backend.py (7), test_conflict_service.py (8), test_evidence_edge_cases.py (5), test_genomic_annotations.py (8), test_llm_and_chat.py (21), test_rsid_verification.py (6), and test_validation_audit.py (14). Passed: 69/69 (100%) in 11.04s.", bold_prefix="2. Comprehensive Backend Pytest Suite: ")
    add_p("Next.js 14.2.35 production build compiled cleanly with 0 TypeScript errors and 0 lint warnings, generating 6 optimized static/dynamic routes.", bold_prefix="3. Frontend Production Compilation: ")
    add_p("scripts/browser_validate.py automated a headless Google Chrome session via Chrome DevTools Protocol at 1440x900 resolution on completed analysis run_44d6afec9037. Confirmed 0 console errors, 0 failed API requests, and verified all 14 feature rows for BRCA1 and GNAS.", bold_prefix="4. Chrome DevTools Protocol Live Validation: ")

    # ==========================
    # 14. EXPERIMENTAL RESULTS
    # ==========================
    add_h1("14. Experimental Results")
    add_p("Consolidated empirical findings across evaluation benchmarks:")
    
    add_h2("Diagnostic Candidate Variant Ranking Benchmark (scripts/benchmark_ranking.py)")
    add_p("Evaluated across 50 simulated clinical diagnostic cases (1 true causal pathogenic variant spiked among 19 benign background variants from held-out genes):")
    
    rank_table = doc.add_table(rows=6, cols=3)
    rank_headers = ["Ranking Metric", "Measured Value", "Clinical Interpretation"]
    for j, h in enumerate(rank_headers):
        rank_table.cell(0, j).paragraphs[0].add_run(h)
    rank_rows = [
        ("Recall@1", "0.4400 (44.0%)", "In 44% of cases, the causal variant was ranked as the top #1 candidate."),
        ("Recall@5", "0.7400 (74.0%)", "In 74% of cases, the causal variant was within the top 5 candidates."),
        ("Recall@10", "0.8600 (86.0%)", "In 86% of cases, the causal variant was within the top 10 candidates."),
        ("Mean Reciprocal Rank (MRR)", "0.5756", "High harmonic ranking efficiency across patient exomes."),
        ("Median Rank", "2.0", "Typical position of causal variant is #2 among 20 candidates.")
    ]
    for i, row in enumerate(rank_rows):
        for j, val in enumerate(row):
            rank_table.cell(i+1, j).paragraphs[0].add_run(val)
    style_table(rank_table)
    doc.add_paragraph().paragraph_format.space_after = Pt(6)

    add_h2("Feature Ablation Analysis (Gene-Held-Out Split)")
    add_p("Evaluates the performance contribution of integrating ClinGen gene-disease curations alongside variant-level sequence features:")
    
    abl_table = doc.add_table(rows=3, cols=5)
    abl_headers = ["Configuration", "ROC-AUC", "PR-AUC", "F1-Score", "Recall (Sensitivity)"]
    for j, h in enumerate(abl_headers):
        abl_table.cell(0, j).paragraphs[0].add_run(h)
    abl_rows = [
        ("Variant-Level Features Only", "0.7701", "0.7962", "0.6709", "0.5802"),
        ("Combined (Variant + ClinGen)", "0.7941", "0.8360", "0.7421", "0.7380")
    ]
    for i, row in enumerate(abl_rows):
        for j, val in enumerate(row):
            abl_table.cell(i+1, j).paragraphs[0].add_run(val)
    style_table(abl_table)
    doc.add_paragraph().paragraph_format.space_after = Pt(6)

    # ==========================
    # 15. SCIENTIFIC LIMITATIONS
    # ==========================
    add_h1("15. Scientific Limitations and Threats to Validity")
    add_p("To uphold research integrity, key methodological limitations are explicitly established:")
    add_p("The model was trained on a 50:50 balanced ClinVar candidate panel. In real clinical whole-exome sequencing, benign variants outnumber pathogenic mutations by >1,000:1. The model score is a relative Prioritization Score, NOT a posterior probability of Mendelian pathogenicity.", bold_prefix="1. Retrospective Case-Control Ascertainment Bias: ")
    add_p("SIFT and PolyPhen-2 evaluate amino-acid substitutions and are missing (>99.7%) for frameshifts and indels. gnomAD AF is unobserved (99.2%) for private mutations. Preserving nulls rather than zero-imputing is mathematically sound, but limits the predictive power of in silico scores for novel variants.", bold_prefix="2. Annotation Sparsity: ")
    add_p("In benchmark_ranking.py, Recall@20 is mathematically guaranteed to equal 1.0 because cohort size equals 20. Reporting Recall@20 as a clinical achievement is a tautological exaggeration; the meaningful metrics are Recall@1 (44%) and Median Rank (#2).", bold_prefix="3. Ranking Metric Tautology: ")
    add_p("Regex citation validation verifies the presence of PMIDs in prompt context, but does NOT perform Natural Language Inference (NLI) semantic entailment. It cannot detect whether a model cites a real paper while misinterpreting its experimental conclusions.", bold_prefix="4. Syntactic Validation vs Semantic Entailment: ")

    # ==========================
    # 16. SECURITY & PRIVACY
    # ==========================
    add_h1("16. Security and Privacy Considerations")
    add_p(
        "1. Protected Health Information (PHI): The portal displays a prominent HIPAA PHI notice. Users must scrub patient names, medical record numbers (MRNs), and hospital identifiers prior to upload.\n"
        "2. Path Traversal Defense: File and report endpoints sanitize run_id and filename strings using os.path.basename() and path delimiter stripping (verified in test_path_traversal_protection).\n"
        "3. Upload Safeguards: Hard limits of 50 MB file size and 5,000 variants per run prevent denial-of-service.\n"
        "4. Secret Management: Zero hardcoded API keys. Local Ollama engine requires no external cloud credentials."
    )

    # ==========================
    # 17. CONCLUSION & FUTURE WORK
    # ==========================
    add_h1("17. Conclusion and Future Work")
    add_p(
        "GeneCopilot AI successfully establishes a clinically disciplined, transparent, and reproducible paradigm for computational genomic variant prioritization. "
        "By enforcing strict gene-held-out evaluation, exact TreeExplainer SHAP additivity, a 5-state genomic annotation engine, and a Two-Tier RAG architecture powered by local Ollama LLMs, "
        "the system addresses the critical vulnerabilities of data leakage, black-box opacity, zero-imputation artifacts, and generative hallucination."
    )
    add_p(
        "Future Research Roadmap:\n"
        "• Deep Non-Coding Integration: Incorporate genome-wide non-coding variant predictors (e.g., SpliceAI for cryptic splice mutations).\n"
        "• Semantic NLI Entailment: Implement a cross-encoder Natural Language Inference model to verify semantic claim support beyond syntactic PMID matching.\n"
        "• Distributed Cloud Infrastructure: Containerize services via Docker Compose, migrate persistence to PostgreSQL and AWS S3, and deploy Celery/Redis background task queues for high-throughput institutional WES/WGS cohorts."
    )

    # ==========================
    # 18. REFERENCES
    # ==========================
    add_h1("18. References")
    refs = [
        "Adzhubei, I. A., Schmidt, S., Peshkin, L., Ramensky, V. E., Gerasimova, A., Bork, P., Kondrashov, A. S., & Sunyaev, S. R. (2010). A method and server for predicting damaging missense mutations. Nature Methods, 7(4), 248–249.",
        "Bodunova, N. A., Naigovzina, N. B., Khatkov, I. E., Mineeva, D. T., & Patrushev, M. A. (2026). Implementation of a dynamic surveillance program for early cancer detection in healthy individuals carrying pathogenic variants. Problemy Sotsialnoi Gigieny, Zdravookhraneniia i Istorii Meditsiny, 34(4), 911–916. [PMID: 42850863]",
        "Chen, T., & Guestrin, C. (2016). XGBoost: A scalable tree boosting system. In Proceedings of the 22nd ACM SIGKDD International Conference on Knowledge Discovery and Data Mining (pp. 785–794).",
        "Grimm, D. G., Azencott, C. A., Aicheler, F., Gieraths, U., MacArthur, D. G., Samocha, K. E., Cooper, D. N., Stenson, P. D., Daly, M. J., Smoller, J. W., & Borgwardt, K. M. (2015). The evaluation of tools used to predict the impact of missense variants is hindered by two types of circularity. Human Mutation, 36(5), 513–523.",
        "Ioannidis, N. M., Rothstein, J. H., Pejaver, V., Middha, S., McDonnell, S. K., Baheti, S., Musolf, A., Ohanian, V., Jenkins, G., Giles, G. G., Hopper, J. L., Southey, M. C., Zheng, S. L., Chang, B. L., Isaacs, W. B., Xu, J., Batzler, A., Larson, N. C., Schaid, D. J., ... & Sieh, W. (2016). REVEL: An ensemble method for predicting the pathogenicity of rare missense variants. The American Journal of Human Genetics, 99(4), 877–885.",
        "Karczewski, K. J., Francioli, L. C., Tiao, G., Cummings, B. B., Alföldi, J., Wang, Q., Collins, R. L., Laricchia, K. M., Ganna, A., Birnbaum, D. P., Gauthier, L. D., Brand, H., Solomonson, M., Watts, N. A., Rhodes, D., Singer-Berk, M., England, E. M., Seaby, E. G., Kosmicki, J. A., ... & MacArthur, D. G. (2020). The mutational constraint spectrum quantified from variation in 141,456 humans. Nature, 581(7809), 434–443.",
        "Kim, Y., Landry, T. C., Seifer, L., LaVasseur, C., & Martens, K. (2026). Hyperferritinemia: Pathophysiology, etiologies, and diagnostic approach. European Journal of Haematology, 116(2), e70285. [PMID: 42559859]",
        "Landrum, M. J., Lee, J. M., Benson, M., Brown, G. R., Chao, C., Chitipothu, S., Falx, P. X., Hart, J., Hoffman, D., Jang, W., Karapetyan, K., Katz, K., Liu, C., Maddipatla, Z., Malheiro, A., McDaniel, K., Ovetsky, M., Riley, G., Zhou, G., ... & Kattman, B. L. (2018). ClinVar: Improving access to variant interpretations and supporting evidence. Nucleic Acids Research, 46(D1), D1062–D1067.",
        "Lev, T., Samy, A. L. P. A., Mallya, S., Adam, I., & Pueschl, D. (2026). Cell-of-origin shapes tumor subtype in BRCA1-driven malignancies. bioRxiv, 2026.09.29.755499. [PMID: 42856270]",
        "Lewis, P., Perez, E., Piktus, A., Petroni, F., Karpukhin, V., Goyal, N., Küttler, H., Lewis, M., Yih, W. T., Rocktäschel, T., Riedel, S., & Kiela, D. (2020). Retrieval-augmented generation for knowledge-intensive NLP tasks. Advances in Neural Information Processing Systems, 33, 9459–9474.",
        "Lundberg, S. M., & Lee, S. I. (2017). A unified approach to interpreting model predictions. Advances in Neural Information Processing Systems, 30, 4765–4774.",
        "Lyra, P. C. M., Brito, S., Parsons, M., Hu, C., & Nepomuceno, T. C. (2026). Large-scale integration of functional assay data for the resolution of germline BRCA1 and BRCA2 variants of uncertain significance. The American Journal of Human Genetics, 113(10), 1845–1858. [PMID: 42863474]",
        "McLaren, W., Gil, L., Hunt, S. E., Riat, H. S., Ritchie, G. R., Thormann, A., Flicek, P., & Cunningham, F. (2016). The Ensembl Variant Effect Predictor. Genome Biology, 17(1), 122.",
        "Ng, P. C., & Henikoff, S. (2003). SIFT: Predicting amino acid changes that affect protein function. Nucleic Acids Research, 31(13), 3812–3814.",
        "Petridis, S., Rodriguez, K. B., Punjabi, N., De La Cruz-Munoz, N., & Bernal-Mizrachi, E. (2026). Clinical presentation of a patient with hemochromatosis after bariatric surgery with HFE (H63D) mutation. Journal of Investigative Medicine High Impact Case Reports, 14, 232470962612865. [PMID: 42572894]",
        "Praneeth, R. N. (2026). Ferritin normalization is not disease control in HFE-related hemochromatosis: Residual risk, transferrin saturation, and the hepcidin-ferroportin axis. European Journal of Haematology, 116(1), e70327. [PMID: 42764193]",
        "Rehm, H. L., Berg, J. S., Brooks, L. D., Bustamante, C. D., Evans, J. P., Landrum, M. J., Ledbetter, D. H., Maglott, D. R., Martin, C. L., Nussbaum, R. L., Plon, S. E., Ramos, E. M., Sherry, S. T., & Watson, M. S. (2015). ClinGen—the Clinical Genome Resource. New England Journal of Medicine, 372(23), 2235–2242.",
        "Rentzsch, P., Witten, D., Cooper, G. M., Shendure, J., & Kircher, M. (2019). CADD: Predicting the deleteriousness of variants throughout the human genome. Nucleic Acids Research, 47(D1), D886–D894.",
        "Richards, S., Aziz, N., Bale, S., Bick, D., Das, S., Gastier-Foster, J., Grody, W. W., Hegde, M., Lyon, E., Spector, E., Voelkerding, K., & Rehm, H. L. (2015). Standards and guidelines for the interpretation of sequence variants: A joint consensus recommendation of the American College of Medical Genetics and Genomics and the Association for Molecular Pathology. Genetics in Medicine, 17(5), 405–424."
    ]
    for ref in refs:
        p_ref = doc.add_paragraph()
        p_ref.paragraph_format.left_indent = Inches(0.5)
        p_ref.paragraph_format.first_line_indent = Inches(-0.5)
        p_ref.paragraph_format.space_after = Pt(4)
        r = p_ref.add_run(ref)
        r.font.size = Pt(9.5)
        r.font.color.rgb = DARK

    os.makedirs(os.path.dirname(output_path), exist_ok=True)
    doc.save(output_path)
    print(f"Successfully generated research report: {output_path} ({os.path.getsize(output_path)} bytes)")

def create_presentation_pptx(output_path="docs/GeneCopilot_AI_Project_Defense.pptx"):
    print(f"Generating Presentation Slides: {output_path}...")
    prs = Presentation()
    # 16:9 Widescreen
    prs.slide_width = PptInches(13.333)
    prs.slide_height = PptInches(7.5)
    blank_layout = prs.slide_layouts[6]
    
    # Color palette
    COLOR_BG = PptRGBColor(248, 250, 252)       # #F8FAFC
    COLOR_PRIMARY = PptRGBColor(30, 58, 138)    # #1E3A8A Navy
    COLOR_SECONDARY = PptRGBColor(2, 132, 199)  # #0284C7 Sky Blue
    COLOR_DARK = PptRGBColor(15, 23, 42)        # #0F172A
    COLOR_MUTED = PptRGBColor(100, 116, 139)    # #64748B
    COLOR_CARD = PptRGBColor(255, 255, 255)     # White
    COLOR_EMERALD = PptRGBColor(16, 185, 129)   # #10B981
    COLOR_AMBER = PptRGBColor(245, 158, 11)     # #F59E0B
    
    def set_slide_bg(slide):
        bg = slide.background
        fill = bg.fill
        fill.solid()
        fill.fore_color.rgb = COLOR_BG

    def add_header(slide, title_text, category_text="GENECOPILOT AI — ACADEMIC DEFENSE"):
        header_box = slide.shapes.add_textbox(PptInches(0.8), PptInches(0.4), PptInches(11.733), PptInches(1.1))
        tf = header_box.text_frame
        tf.word_wrap = True
        tf.margin_top = tf.margin_bottom = tf.margin_left = tf.margin_right = 0
        
        # Category pill/subtitle
        p_cat = tf.paragraphs[0]
        p_cat.text = category_text.upper()
        p_cat.font.size = PptPt(10)
        p_cat.font.bold = True
        p_cat.font.color.rgb = COLOR_SECONDARY
        
        # Title
        p_title = tf.add_paragraph()
        p_title.text = title_text
        p_title.font.size = PptPt(24)
        p_title.font.bold = True
        p_title.font.color.rgb = COLOR_PRIMARY
        p_title.space_before = PptPt(4)

    def add_card(slide, left, top, width, height, title, items, badge_text=None, border_color=None):
        card = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, PptInches(left), PptInches(top), PptInches(width), PptInches(height))
        card.fill.solid()
        card.fill.fore_color.rgb = COLOR_CARD
        card.line.color.rgb = border_color if border_color else PptRGBColor(226, 232, 240)
        card.line.width = PptPt(1)
        
        tf = card.text_frame
        tf.word_wrap = True
        tf.margin_top = PptInches(0.2)
        tf.margin_left = PptInches(0.25)
        tf.margin_right = PptInches(0.25)
        tf.margin_bottom = PptInches(0.2)
        
        p_title = tf.paragraphs[0]
        p_title.text = title
        p_title.font.size = PptPt(14)
        p_title.font.bold = True
        p_title.font.color.rgb = COLOR_PRIMARY
        
        if badge_text:
            p_badge = tf.add_paragraph()
            p_badge.text = f"[{badge_text}]"
            p_badge.font.size = PptPt(9)
            p_badge.font.bold = True
            p_badge.font.color.rgb = COLOR_SECONDARY
            p_badge.space_after = PptPt(6)
            
        for item in items:
            p = tf.add_paragraph()
            p.text = f"•  {item}"
            p.font.size = PptPt(11)
            p.font.color.rgb = COLOR_DARK
            p.space_before = PptPt(4)
            p.space_after = PptPt(2)

    # ----------------------------------------------------
    # SLIDE 1: TITLE SLIDE
    # ----------------------------------------------------
    s1 = prs.slides.add_slide(blank_layout)
    set_slide_bg(s1)
    
    title_card = s1.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, PptInches(1.0), PptInches(1.2), PptInches(11.333), PptInches(5.1))
    title_card.fill.solid()
    title_card.fill.fore_color.rgb = PptRGBColor(30, 58, 138)
    title_card.line.fill.background()
    
    tf1 = title_card.text_frame
    tf1.word_wrap = True
    tf1.margin_top = PptInches(0.7)
    tf1.margin_left = PptInches(0.8)
    tf1.margin_right = PptInches(0.8)
    
    p = tf1.paragraphs[0]
    p.text = "FINAL YEAR RESEARCH CAPSTONE PROJECT"
    p.font.size = PptPt(12)
    p.font.bold = True
    p.font.color.rgb = PptRGBColor(125, 211, 252) # Light blue
    
    p = tf1.add_paragraph()
    p.text = "GeneCopilot AI"
    p.font.size = PptPt(42)
    p.font.bold = True
    p.font.color.rgb = PptRGBColor(255, 255, 255)
    p.space_before = PptPt(8)
    
    p = tf1.add_paragraph()
    p.text = "An Explainable AI & Retrieval-Augmented Generation Framework for Genomic Variant Prioritization and Evidence-Grounded Interpretation"
    p.font.size = PptPt(16)
    p.font.color.rgb = PptRGBColor(226, 232, 240)
    p.space_before = PptPt(10)
    p.space_after = PptPt(24)
    
    p = tf1.add_paragraph()
    p.text = "Domain: DNA Sequencing & Clinical Bioinformatics  |  Assembly: GRCh38\nDepartment of Computer Science & Engineering  |  Amrita Vishwa Vidyapeetham\nAcademic Date: October 14, 2026"
    p.font.size = PptPt(11)
    p.font.color.rgb = PptRGBColor(186, 230, 253)

    # ----------------------------------------------------
    # SLIDE 2: MOTIVATION & PROBLEM STATEMENT
    # ----------------------------------------------------
    s2 = prs.slides.add_slide(blank_layout)
    set_slide_bg(s2)
    add_header(s2, "Clinical Motivation & The Variant Bottleneck", "Clinical Problem Statement")
    
    add_card(s2, 0.8, 1.8, 5.7, 5.0, "The Diagnostic Odyssey", [
        "Whole-Exome Sequencing (WES) generates 20,000–50,000 raw variants per patient exome.",
        "Even after common population frequency filtering, 200–500 candidate variants remain.",
        "Clinical geneticists must manually synthesize conservation, population databases, and literature.",
        "Manual ACMG/AMP curation requires 30–90 minutes per variant.",
        "The resulting clinical bottleneck delays critical diagnosis for rare diseases and oncology."
    ], badge_text="CLINICAL NGS CHALLENGE", border_color=PptRGBColor(239, 68, 68))
    
    add_card(s2, 6.8, 1.8, 5.7, 5.0, "Critical Failure Modes in Existing Tools", [
        "Gene-Level Data Leakage: Standard tools partition variants randomly, memorizing high-frequency genes (BRCA1, TP53) instead of generalizable biology.",
        "Silent Zero-Imputation: Missing scores (SIFT/PolyPhen/gnomAD) are naively replaced with 0.0, distorting ML predictions.",
        "Black-Box Opacity: Deep learning outputs lack biologically additive local explanations.",
        "Generative Hallucination: Commercial LLMs fabricate PMIDs and confuse gene-disease validity with variant pathogenicity."
    ], badge_text="COMPUTATIONAL GAPS", border_color=PptRGBColor(245, 158, 11))

    # ----------------------------------------------------
    # SLIDE 3: OBJECTIVES & RESEARCH CONTRIBUTIONS
    # ----------------------------------------------------
    s3 = prs.slides.add_slide(blank_layout)
    set_slide_bg(s3)
    add_header(s3, "Project Objectives & Key Technical Contributions", "Scope and Innovations")
    
    add_card(s3, 0.8, 1.8, 3.7, 5.0, "1. Leakage-Free ML", [
        "Engineered 14 molecular & sequence features.",
        "Trained on 10,000 ClinVar GRCh38 curated variants (2+ stars).",
        "Evaluated on strict Gene-Held-Out Split (530 completely isolated genes; N=2,168 test variants).",
        "ROC-AUC: 0.7941, PR-AUC: 0.8360, Sensitivity: 73.80%."
    ], badge_text="GENERALIZED INFERENCE")
    
    add_card(s3, 4.8, 1.8, 3.7, 5.0, "2. Exact Local XAI", [
        "TreeExplainer SHAP game-theoretic attributions.",
        "Exact log-odds additivity mathematically verified (zero discrepancy vs predict_proba).",
        "Neutral statistical wording enforced in all explanations (learned associations vs causality).",
        "Local feature attribution charts."
    ], badge_text="EXACT EXPLAINABILITY")
    
    add_card(s3, 8.8, 1.8, 3.7, 5.0, "3. Grounded Two-Tier RAG", [
        "Two-Tier taxonomy: ClinGen gene validity (Tier 1) vs ClinVar/PubMed (Tier 2).",
        "Deterministic Conflict Detection categorized into Major/VUS discordance.",
        "Real Local LLM Engine (Ollama: Gemma-3-4B, Qwen-Coder-3B, DeepSeek-R1-7B).",
        "Automated post-generation Citation Auditor (100% detection rate)."
    ], badge_text="HALLUCINATION-FREE NLP")

    # ----------------------------------------------------
    # SLIDE 4: SYSTEM ARCHITECTURE
    # ----------------------------------------------------
    s4 = prs.slides.add_slide(blank_layout)
    set_slide_bg(s4)
    add_header(s4, "End-to-End System Architecture", "Computational Workflow")
    
    add_card(s4, 0.8, 1.8, 2.7, 5.0, "1. Ingestion Tier", [
        "Strict GRCh38 assembly check (rejects GRCh37).",
        "Multiallelic ALT splitting (G>A,C -> distinct rows).",
        "Allele-specific rsID verification via dbSNP.",
        "5-state annotation engine (preserves nulls)."
    ], badge_text="VCF NORMALIZATION")
    
    add_card(s4, 3.8, 1.8, 2.7, 5.0, "2. ML & SHAP", [
        "14-feature synthesis via ColumnTransformer.",
        "XGBoost scoring (gene-held-out trained).",
        "TreeExplainer local SHAP attributions.",
        "Ranked candidate outputs (JSON / CSV)."
    ], badge_text="PRIORITIZATION ENGINE")
    
    add_card(s4, 6.8, 1.8, 2.7, 5.0, "3. Evidence RAG", [
        "Tier 1: 3,705 ClinGen curations.",
        "Tier 2A: 10,000 ClinVar records.",
        "Tier 2B: PubMed Entrez & authentic cache.",
        "Deterministic conflict analysis."
    ], badge_text="EVIDENCE AGGREGATION")
    
    add_card(s4, 9.8, 1.8, 2.7, 5.0, "4. UI & Local AI", [
        "Next.js 14 App Router + Tailwind.",
        "Local Ollama provider (0 mock templates).",
        "Post-generation citation auditor.",
        "Analysis-scoped conversational chat."
    ], badge_text="INTERPRETATION PORTAL")

    # ----------------------------------------------------
    # SLIDE 5: DATASET & SPLIT METHODOLOGY
    # ----------------------------------------------------
    s5 = prs.slides.add_slide(blank_layout)
    set_slide_bg(s5)
    add_header(s5, "Dataset Engineering & Anti-Leakage Partitioning", "Rigorous Methodology")
    
    add_card(s5, 0.8, 1.8, 5.7, 5.0, "10,000 ClinVar GRCh38 Panel", [
        "Balanced Panel: 5,000 Pathogenic / Likely Pathogenic (Class 1) and 5,000 Benign / Likely Benign (Class 0).",
        "High-Confidence Filter: Review status >= 2 gold stars (multiple submitters or expert panel).",
        "Exact 14-Feature Schema: 11 numerical (sequence lengths, indel delta, GC%, frameshift, ClinGen definitive, SIFT, PolyPhen, gnomAD) and 3 categorical (transition/transversion, variant type, ClinGen MOI).",
        "Strict Null Preservation: SIFT (9,973 nulls), PolyPhen (9,976 nulls), and gnomAD (9,924 nulls) preserved as true nulls without zero fabrication."
    ], badge_text="CURATED TRAINING DATA")
    
    add_card(s5, 6.8, 1.8, 5.7, 5.0, "Evaluation Split Comparison", [
        "Split 1: Variant-Disjoint Split (80/20 random partition)",
        "  - Variant Overlap = 0, but Gene Overlap = 811 genes.",
        "  - Suffers from intra-gene domain leakage and memorization.",
        "Split 2: Gene-Held-Out Split (Group partition on GeneSymbol)",
        "  - Train: 7,832 variants (2,123 genes) | Test: 2,168 variants (530 genes).",
        "  - Variant Overlap = 0, Gene Overlap = 0 (PURE ISOLATION).",
        "  - True test of generalization to uncharacterized disease genes."
    ], badge_text="ANTI-LEAKAGE AUDIT", border_color=PptRGBColor(5, 150, 105))

    # ----------------------------------------------------
    # SLIDE 6: MODEL EVALUATION & REPRODUCIBILITY
    # ----------------------------------------------------
    s6 = prs.slides.add_slide(blank_layout)
    set_slide_bg(s6)
    add_header(s6, "Machine Learning Evaluation & Reproducibility", "Empirical Validation")
    
    add_card(s6, 0.8, 1.8, 5.7, 5.0, "Independent Gene-Held-Out Benchmark", [
        "Evaluated on N = 2,168 variants (1,191 Pathogenic, 977 Benign):",
        "  • ROC-AUC: 0.7941",
        "  • PR-AUC: 0.8360 (Selected Model: XGBoost)",
        "  • Sensitivity (Recall): 73.80% (vs 62.97% Logistic Regression)",
        "  • Specificity: 69.40%  |  Precision: 74.62%",
        "  • Overall Accuracy: 71.82%  |  F1-Score: 0.7421",
        "Confusion Matrix: TN = 678, FP = 299, FN = 312, TP = 879.",
        "100% Numerical Match verified in scripts/verify_model_reproducibility.py."
    ], badge_text="SAVED ARTIFACT VERIFICATION", border_color=PptRGBColor(30, 58, 138))
    
    add_card(s6, 6.8, 1.8, 5.7, 5.0, "Clinical Candidate Ranking Simulation", [
        "Synthetic Spike-In Experiment (scripts/benchmark_ranking.py):",
        "  - 50 patient cases: 1 true pathogenic causal variant spiked among 19 benign background variants from held-out genes (N=20/case).",
        "  • Recall@1: 44.0% (True causal ranked #1 in 44% of cases)",
        "  • Recall@5: 74.0% (Causal variant in top 5 in 74% of cases)",
        "  • Recall@10: 86.0% (Causal variant in top 10 in 86% of cases)",
        "  • Mean Reciprocal Rank (MRR): 0.5756",
        "  • Median Rank: 2.0 (Median causal position is #2)",
        "  - Recall@20 = 100% is recognized as a mathematical tautology (cohort size = 20), not a clinical claim."
    ], badge_text="DIAGNOSTIC SIMULATION", border_color=PptRGBColor(2, 132, 199))

    # ----------------------------------------------------
    # SLIDE 7: SHAP EXPLAINABILITY
    # ----------------------------------------------------
    s7 = prs.slides.add_slide(blank_layout)
    set_slide_bg(s7)
    add_header(s7, "Exact Game-Theoretic SHAP Explainability", "Local & Global Interpretability")
    
    add_card(s7, 0.8, 1.8, 5.7, 5.0, "Mathematical Exactness & Additivity", [
        "TreeExplainer computes exact Shapley values from cooperative game theory in polynomial time.",
        "Additivity Condition:",
        "  log( P / (1-P) ) = E[f(x)] + SUM( phi_i )",
        "Verified with 0.000000 discrepancy vs model predict_proba in regression test suite.",
        "Neutral Scientific Wording: Framed strictly as learned statistical associations in training data, not biological causality.",
        "Local feature attribution charts display directional log-odds impact for every prioritized variant."
    ], badge_text="ZERO-ERROR ADDITIVITY")
    
    add_card(s7, 6.8, 1.8, 5.7, 5.0, "Global Feature Importance Hierarchy", [
        "Mean Absolute SHAP Value (|phi|) across Gene-Held-Out Test Set:",
        "  1. num__is_snv (0.7905): Indels vs SNVs capture high frameshift likelihood.",
        "  2. num__clingen_is_definitive (0.3567): Curated gene-disease validity.",
        "  3. cat__transition_transversion (0.2134): Mutational constraint.",
        "  4. num__gc_content_ref (0.1876): Exonic & CpG island density.",
        "  5. cat__clingen_moi_AD (0.1745): Autosomal Dominant inheritance.",
        "  6. num__ref_len (0.0735): Deletion length impact.",
        "  7. num__indel_length_delta (0.0663): Non-triplet coding disruption."
    ], badge_text="GLOBAL IMPACT RANKING")

    # ----------------------------------------------------
    # SLIDE 8: TWO-TIER RAG & LOCAL LLM
    # ----------------------------------------------------
    s8 = prs.slides.add_slide(blank_layout)
    set_slide_bg(s8)
    add_header(s8, "Two-Tier Evidence Retrieval & Real Local LLM", "Grounded Synthesis")
    
    add_card(s8, 0.8, 1.8, 5.7, 5.0, "Two-Tier Evidence Taxonomy", [
        "Tier 1: Gene-Level Validity (ClinGen)",
        "  - 3,705 normalized curations (Definitive, Strong, Moderate).",
        "  - Segregated to prevent attributing gene validity as variant proof.",
        "Tier 2A: Variant-Level Consensus (ClinVar)",
        "  - 10,000 curated records with review stars (0–4) & submissions.",
        "Tier 2B: Authentic Scientific Literature (PubMed)",
        "  - Real PMIDs (e.g. 42863474, 42764193, 42572894) with journal provenance, DOIs, and abstracts.",
        "Median retrieval latency: < 15 milliseconds across local caches."
    ], badge_text="TAXONOMIC BOUNDARIES")
    
    add_card(s8, 6.8, 1.8, 5.7, 5.0, "Real Local LLM Engine (Ollama)", [
        "MockLLMProvider completely removed; 0 mock templates.",
        "Runs locally via Ollama (http://127.0.0.1:11434): Gemma-3-4B, Qwen-Coder-3B, DeepSeek-R1-7B.",
        "Dynamic Model Discovery (/api/tags) & Live Inference Probe.",
        "Prompt Fencing: Untrusted inputs wrapped in strict delimiters.",
        "Automated Citation Auditor: Scans generated text for PMIDs/MONDO codes; 100% detection rate on hallucinated citations.",
        "Analysis-Scoped Chat Assistant with session isolation."
    ], badge_text="PRIVACY-PRESERVING AI", border_color=PptRGBColor(16, 185, 129))

    # ----------------------------------------------------
    # SLIDE 9: CONFLICT DETECTION SERVICE
    # ----------------------------------------------------
    s9 = prs.slides.add_slide(blank_layout)
    set_slide_bg(s9)
    add_header(s9, "Evidence Conflict Detection & Discordance Taxonomy", "Clinical Discordance")
    
    add_card(s9, 0.8, 1.8, 5.7, 5.0, "Deterministic Conflict Taxonomy", [
        "ClinVar often contains discordant submissions from multiple labs.",
        "GeneCopilot AI rejects majority-vote collapsing and categorizes:",
        "  • MAJOR_DISCORDANCE (High): Pathogenic vs Benign assertions.",
        "    -> Flags high clinical ambiguity; mandates MDT review.",
        "  • VUS_DISCORDANCE (Moderate): Pathogenic/Benign vs VUS.",
        "    -> Recommends review of submitter criteria & assertion dates.",
        "  • SUBMISSION_DISCORDANCE (Moderate): Explicit ClinVar flags.",
        "  • CONSENSUS_REACHED (None): Concordant assertions.",
        "  • NOT_DETERMINED (None): Uncurated variants."
    ], badge_text="DISCORDANCE CATEGORIES")
    
    add_card(s9, 6.8, 1.8, 5.7, 5.0, "Single-Record Guard & Rule Validation", [
        "Single-Record Guard:",
        "  - If only 1 aggregated ClinVar record exists, the system refuses to infer 'no conflict'.",
        "  - Reports: 'A Pathogenic / Likely Pathogenic consensus is reported in the available aggregated ClinVar record. The available records are insufficient to independently establish whether conflicting variant-level submissions exist.'",
        "Rule Verification (scripts/evaluate_conflicts.py):",
        "  - Evaluated on 60 synthetic clinical submission profiles.",
        "  - Achieved Precision: 1.0, Recall: 1.0, F1: 1.0 (Unit rule verification, confirming adherence to clinical specification)."
    ], badge_text="SINGLE-RECORD SAFEGUARD", border_color=PptRGBColor(245, 158, 11))

    # ----------------------------------------------------
    # SLIDE 10: APPLICATION SCREENSHOTS & LIVE VALIDATION
    # ----------------------------------------------------
    s10 = prs.slides.add_slide(blank_layout)
    set_slide_bg(s10)
    add_header(s10, "Full-Stack Implementation & Live Browser Inspection", "Verified User Interface")
    
    # Check screenshots
    ss1_path = "data/analysis/screenshots/01_analysis_overview_10_variants.png"
    ss2_path = "data/analysis/screenshots/02_brca1_modal_raw_features.png"
    
    if os.path.exists(ss1_path) and os.path.exists(ss2_path):
        s10.shapes.add_picture(ss1_path, PptInches(0.8), PptInches(1.8), width=PptInches(5.7))
        s10.shapes.add_picture(ss2_path, PptInches(6.8), PptInches(1.8), width=PptInches(5.7))
        
        lbl_box = s10.shapes.add_textbox(PptInches(0.8), PptInches(5.6), PptInches(11.7), PptInches(1.5))
        tf_lbl = lbl_box.text_frame
        tf_lbl.word_wrap = True
        p1 = tf_lbl.paragraphs[0]
        p1.text = "Left: Prioritized 10-Variant Patient Cohort Table (Rank #1 to #10, Priority Scores, Consequence Pills, Action Controls).\nRight: BRCA1 Variant Detail Modal (Raw Input Features Table: SIFT/PolyPhen 'Not applicable', gnomAD 'Not found in cohort', preserved nulls, disclaimer)."
        p1.font.size = PptPt(11)
        p1.font.color.rgb = COLOR_DARK
        
        p2 = tf_lbl.add_paragraph()
        p2.text = "Verified live via Chrome DevTools Protocol automation (scripts/browser_validate.py): 0 console errors, 0 failed API calls."
        p2.font.size = PptPt(10)
        p2.font.bold = True
        p2.font.color.rgb = COLOR_EMERALD
    else:
        add_card(s10, 0.8, 1.8, 11.7, 5.0, "Verified UI Architecture", [
            "Next.js 14 App Router (pages: /, /dashboard, /upload, /analyses/[id]).",
            "Responsive 10-Variant Prioritization Table with aligned rank, consequence, and score pills.",
            "Raw Input Features Table displaying 5 canonical states with preserved unimputed nulls.",
            "SHAP Local Attribution Drawer & Slide-Over Analysis Chat Assistant.",
            "Multi-format report exports (CSV, JSON, standalone styled HTML)."
        ])

    # ----------------------------------------------------
    # SLIDE 11: LIMITATIONS & FUTURE WORK
    # ----------------------------------------------------
    s11 = prs.slides.add_slide(blank_layout)
    set_slide_bg(s11)
    add_header(s11, "Scientific Limitations & Engineering Roadmap", "Threats to Validity")
    
    add_card(s11, 0.8, 1.8, 5.7, 5.0, "Honest Scientific Boundaries", [
        "Prior Probability Shift: Trained on 50:50 ClinVar panel. In real WES, benigns outnumber pathogenics >1,000:1. Score is an in silico ranking indicator, NOT a calibrated clinical probability.",
        "Annotation Sparsity: SIFT and PolyPhen evaluate substitutions; inapplicable to indels (>99.7% missing). gnomAD AF unobserved (99.2%) for private mutations. Nulls preserved without fabrication.",
        "Ranking Tautology: Recall@20 = 100% is a mathematical consequence of cohort size = 20. Real indicators are Recall@1 (44%) and Median Rank (#2).",
        "Syntactic vs Semantic: Regex citation validation verifies PMID presence, but does not perform Natural Language Inference (NLI) semantic entailment."
    ], badge_text="ACADEMIC RIGOR", border_color=PptRGBColor(245, 158, 11))
    
    add_card(s11, 6.8, 1.8, 5.7, 5.0, "Engineering & Clinical Roadmap", [
        "1. Deep Non-Coding Integration: Incorporate SpliceAI and PrimateAI to evaluate non-coding and cryptic splice variants.",
        "2. Semantic NLI Claim Verifier: Implement cross-encoder entailment checking to verify sentence meaning against cited PubMed abstracts.",
        "3. Distributed Architecture: Containerize with Docker Compose, migrate SQLite to PostgreSQL, and deploy Celery/Redis for multi-gigabyte WGS cohorts.",
        "4. REST API Security: Implement JWT authentication and Role-Based Access Control (RBAC) prior to hospital network deployment."
    ], badge_text="FUTURE DIRECTIONS", border_color=PptRGBColor(2, 132, 199))

    # ----------------------------------------------------
    # SLIDE 12: CONCLUSION & ACCEPTANCE STATUS
    # ----------------------------------------------------
    s12 = prs.slides.add_slide(blank_layout)
    set_slide_bg(s12)
    add_header(s12, "Conclusion & Final Acceptance Verification", "Summary & Deliverables")
    
    add_card(s12, 0.8, 1.8, 5.7, 5.0, "Summary of Achievements", [
        "1. Generalization Without Leakage: Strict gene-held-out evaluation on 530 genes (ROC-AUC: 0.7941, PR-AUC: 0.8360).",
        "2. Exact Game-Theoretic Explainability: TreeExplainer SHAP additivity verified with 0 error and neutral statistical phrasing.",
        "3. Two-Tier Taxonomic RAG: Clean separation of ClinGen gene validity, ClinVar assertions, and authentic PubMed literature.",
        "4. Real Local LLM: Zero mock templates; powered by local Ollama with dynamic model discovery, live probe, and citation auditing.",
        "5. Diagnostic Utility: Synthetic ranking Recall@1 = 44%, Recall@5 = 74%, Median Rank #2."
    ], badge_text="PROJECT MILESTONES", border_color=PptRGBColor(5, 150, 105))
    
    add_card(s12, 6.8, 1.8, 5.7, 5.0, "Final Verification Metrics", [
        "• Pytest Backend Suite: 69 / 69 PASSED (100%)",
        "• Automated Scientific Regression: 10 / 10 PASSED (100%)",
        "• Next.js Production Build: 6 / 6 Routes Compiled (0 errors)",
        "• Saved Metric Reproducibility: 100% Exact Numerical Match",
        "• Browser DevTools Validation: 0 Console Errors, 0 Failed Calls",
        "Deliverables:",
        "  - docs/GeneCopilot_AI_Research_Report.docx (18 sections)",
        "  - docs/GeneCopilot_AI_Project_Defense.pptx (12 slides)",
        "  - docs/final_submission_checklist.md (Complete Audit)"
    ], badge_text="ACCEPTANCE STATUS", border_color=PptRGBColor(30, 58, 138))

    os.makedirs(os.path.dirname(output_path), exist_ok=True)
    prs.save(output_path)
    print(f"Successfully generated presentation: {output_path} ({os.path.getsize(output_path)} bytes)")

if __name__ == "__main__":
    create_research_report_docx()
    create_presentation_pptx()
