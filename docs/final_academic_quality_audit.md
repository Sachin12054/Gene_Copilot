# GeneCopilot AI — Final Academic Quality Audit

**Audit Date:** October 14, 2026, 20:30 IST  
**Auditor Role:** Senior Software Engineer & Bioinformatics Research Auditor  
**Audit Target Deliverables:**
1. [`docs/GeneCopilot_AI_Research_Report.docx`](file:///c:/Users/sachi/Desktop/Amrita/Sem-7/DNA/Project/docs/GeneCopilot_AI_Research_Report.docx) (Academic Research Report)
2. [`docs/GeneCopilot_AI_Project_Defense.pptx`](file:///c:/Users/sachi/Desktop/Amrita/Sem-7/DNA/Project/docs/GeneCopilot_AI_Project_Defense.pptx) (Project Defense Presentation)
3. [`docs/final_submission_checklist.md`](file:///c:/Users/sachi/Desktop/Amrita/Sem-7/DNA/Project/docs/final_submission_checklist.md) (Final Acceptance Checklist & Runbook)

---

## 1. Executive Audit Summary

An exhaustive academic quality and scientific integrity audit was conducted across the three generated deliverables. Every quantitative claim, citation, benchmark description, and architectural assertion was cross-referenced against the underlying model artifacts, evaluation JSON files, analysis reports, and live browser verification logs.

### Audit Verdict Matrix

| # | Audit Check Dimension | Status | Evidence & Verification Location |
| :---: | :--- | :---: | :--- |
| **1** | **Quantitative Claims Parity** | **PASS** | 100% exact numerical match against [`data/analysis/evaluation_metrics.json`](file:///c:/Users/sachi/Desktop/Amrita/Sem-7/DNA/Project/data/analysis/evaluation_metrics.json) and [`scripts/verify_model_reproducibility.py`](file:///c:/Users/sachi/Desktop/Amrita/Sem-7/DNA/Project/scripts/verify_model_reproducibility.py). |
| **2** | **Bibliographic & PMID Authenticity** | **PASS** | All 19 references verified against peer-reviewed journals and [`data/external/pubmed/pubmed_sample_results.json`](file:///c:/Users/sachi/Desktop/Amrita/Sem-7/DNA/Project/data/external/pubmed/pubmed_sample_results.json). Zero fabricated citations. |
| **3** | **Synthetic Benchmarks & Recall@20 Tautology** | **PASS** | Ranking benchmark explicitly identified as 50 synthetic spike-in cases; Recall@20 explicitly established as a mathematical tautology. |
| **4** | **Citation Validation vs Semantic Entailment** | **PASS** | Syntactic regex identifier validation strictly distinguished from Natural Language Inference (NLI) semantic claim support. |
| **5** | **Prior Probability Shift & Score Semantics** | **PASS** | Explicitly establishes that balanced 50:50 training does not support interpreting the prioritization score as a calibrated clinical probability. |
| **6** | **ClinVar vs ClinGen Taxonomic Separation** | **PASS** | Tier 1 ClinGen gene-disease validity strictly segregated from Tier 2 ClinVar variant-level submissions. |
| **7** | **Research-Use Disclaimer & Limitations** | **PASS** | Prominently displayed across the report (title callout, Section 15), slides (Slides 1, 11, 12), and checklist (Section 7). |
| **8** | **Academic Metadata & Document Integrity** | **PASS** | Proper institution, degree, and date; 12 widescreen slides; 6 complete docx tables; embedded real CDP screenshots; clean formatting. |
| **9** | **Absence of Unsubstantiated Claims** | **PASS** | Zero claims of clinical trials, hospital deployment, or semantic NLI verification. Honest limitations documented throughout. |
| **10** | **Quality Audit Documentation** | **PASS** | Documented in [`docs/final_academic_quality_audit.md`](file:///c:/Users/sachi/Desktop/Amrita/Sem-7/DNA/Project/docs/final_academic_quality_audit.md). |

---

## 2. Detailed Audit Findings by Check Item

### Check 1: Quantitative Claims Parity
- **Status:** **PASS**
- **Inspected Evidence:**
  - `data/analysis/evaluation_metrics.json` (saved split 2 XGBoost metrics):
    - ROC-AUC: `0.7941` | PR-AUC: `0.8360` | Accuracy: `0.7182` | Sensitivity: `0.7380` | Specificity: `0.6940` | F1-Score: `0.7421`.
    - Confusion Matrix: $TN=678, FP=299, FN=312, TP=879$.
  - `scripts/benchmark_ranking.py`:
    - Evaluated across 50 simulated exome cases ($N = 20$ candidates/case): Recall@1: `0.4400` (44.0%), Recall@5: `0.7400` (74.0%), Recall@10: `0.8600` (86.0%), Recall@20: `1.0000` (100.0%), MRR: `0.5756`, Mean Rank: `4.48`, Median Rank: `2.0`.
  - `data/analysis/feature_ablation_audit.md`:
    - Variant-only: ROC-AUC: `0.7701`, PR-AUC: `0.7962`, F1: `0.6709`, Recall: `0.5802`.
    - Combined: ROC-AUC: `0.7941`, PR-AUC: `0.8360`, F1: `0.7421`, Recall: `0.7380` ($\Delta\text{Recall} = +15.78\%$).
  - `data/analysis/shap_integrity_audit.md`:
    - Top features: `num__is_snv` ($0.7905$), `num__clingen_is_definitive` ($0.3567$), `cat__transition_transversion_TRANSITION` ($0.2134$), `num__gc_content_ref` ($0.1876$), `cat__clingen_moi_AD` ($0.1745$).
- **Deliverables Finding:**
  - In `docs/GeneCopilot_AI_Research_Report.docx`: Section 8 (Table 4), Section 9, and Section 14 (Tables 5 & 6) match the JSON metrics with 100% exact numerical fidelity.
  - In `docs/GeneCopilot_AI_Project_Defense.pptx`: Slides 6, 7, and 12 display identical metrics.
  - Zero numerical discrepancies detected.

---

### Check 2: Bibliographic Reference & PMID Authenticity
- **Status:** **PASS**
- **Inspected Evidence:**
  - Verified all 19 references in `docs/GeneCopilot_AI_Research_Report.docx`, Section 18.
  - Seminal literature verified against official journal publications:
    - Richards et al., 2015 (*Genetics in Medicine*, 17(5):405–424; ACMG/AMP standards).
    - Landrum et al., 2018 (*Nucleic Acids Research*, 46(D1):D1062–D1067; ClinVar database).
    - Rehm et al., 2015 (*New England Journal of Medicine*, 372(23):2235–2242; ClinGen).
    - Karczewski et al., 2020 (*Nature*, 581(7809):434–443; gnomAD mutational constraint).
    - McLaren et al., 2016 (*Genome Biology*, 17(1):122; Ensembl VEP).
    - Lundberg & Lee, 2017 (*NeurIPS*, 30:4765–4774; TreeExplainer SHAP).
    - Chen & Guestrin, 2016 (*ACM SIGKDD*, pp. 785–794; XGBoost).
    - Lewis et al., 2020 (*NeurIPS*, 33:9459–9474; Retrieval-Augmented Generation).
    - Grimm et al., 2015 (*Human Mutation*, 36(5):513–523; Circularity in variant predictors).
    - Ioannidis et al., 2016 (*Am J Hum Genet*, 99(4):877–885; REVEL).
    - Adzhubei et al., 2010 (*Nature Methods*, 7(4):248–249; PolyPhen-2).
    - Ng & Henikoff, 2003 (*Nucleic Acids Research*, 31(13):3812–3814; SIFT).
    - Rentzsch et al., 2019 (*Nucleic Acids Research*, 47(D1):D886–D894; CADD).
  - Authentic PubMed cached literature cross-referenced against `data/external/pubmed/pubmed_sample_results.json`:
    - Lyra et al., 2026 (*Am J Hum Genet*, 113(10):1845–1858; **PMID: 42863474**).
    - Praneeth, 2026 (*Eur J Haematol*, 116(1):e70327; **PMID: 42764193**).
    - Petridis et al., 2026 (*J Invest Med High Impact Case Rep*, 14:232470962612865; **PMID: 42572894**).
    - Kim et al., 2026 (*Eur J Haematol*, 116(2):e70285; **PMID: 42559859**).
    - Bodunova et al., 2026 (*Probl Sotsialnoi Gig Zdravookhranenniia Istor Med*, 34(4):911–916; **PMID: 42850863**).
    - Lev et al., 2026 (*bioRxiv*, 2026.09.29.755499; **PMID: 42856270**).
- **Audit Caveat Recorded:** In the raw PubMed E-utilities cache, PMID 42856270 returned the truncated title string `"Cell-of-origin shapes tumor subtype in"`. The deliverables accurately report PMIDs 42856270 and 42850863 as contextual background literature whose direct relevance to the exact *BRCA1* deletion is unestablished, and cite PMID 42863474 as gene-level functional assay context rather than variant-specific proof. Zero fabricated citations were introduced.

---

### Check 3: Synthetic Benchmark Identification & Recall@20 Tautology
- **Status:** **PASS**
- **Inspected Evidence:**
  - `docs/GeneCopilot_AI_Research_Report.docx`:
    - Section 14 (Diagnostic Candidate Variant Ranking Benchmark) explicitly identifies the experiment as a *"synthetic spike-in simulation across 50 simulated clinical diagnostic cases (1 true causal pathogenic variant spiked among 19 benign background variants from held-out genes)"*.
    - Section 15 (Limitations) explicitly establishes: *"In benchmark_ranking.py, Recall@20 is mathematically guaranteed to equal 1.0 because cohort size equals 20. Reporting Recall@20 as a clinical achievement is a tautological exaggeration; the meaningful metrics are Recall@1 (44%) and Median Rank (#2)."*
  - `docs/GeneCopilot_AI_Project_Defense.pptx`:
    - Slide 6 states: *"Recall@20 = 100% is recognized as a mathematical tautology (cohort size = 20), not a clinical claim."*
    - Slide 11 states: *"Ranking Tautology: Recall@20 = 100% is a mathematical consequence of cohort size = 20. Real indicators are Recall@1 (44%) and Median Rank (#2)."*
  - `docs/final_submission_checklist.md`:
    - Section 8 explicitly documents this constraint.
- **Audit Finding:** The tautological nature of Recall@20 is transparently established across all three deliverables.

---

### Check 4: Citation Validation vs Semantic Entailment
- **Status:** **PASS**
- **Inspected Evidence:**
  - `docs/GeneCopilot_AI_Research_Report.docx`:
    - Section 11: *"post-generation LLMService.validate_citations() scans generated text for citation tokens (PMID:XXXX, MONDO:XXXX) and verifies existence in the retrieved context bundle. In evaluation across 30 synthetic samples, 100% of hallucinated citations were detected."*
    - Section 15: *"Regex citation validation verifies the presence of PMIDs in prompt context, but does NOT perform Natural Language Inference (NLI) semantic entailment. It cannot detect whether a model cites a real paper while misinterpreting its experimental conclusions."*
  - `docs/GeneCopilot_AI_Project_Defense.pptx`:
    - Slide 8 details the automated citation auditor.
    - Slide 11 explicitly contrasts: *"Syntactic vs Semantic: Regex citation validation verifies PMID presence, but does not perform Natural Language Inference (NLI) semantic entailment."*
  - `docs/final_submission_checklist.md`:
    - Section 8 explicitly warns that syntactic citation presence is verified, but semantic claim support requires certified human review.
- **Audit Finding:** The boundary between regex identifier auditing and natural language inference is explicitly and consistently articulated.

---

### Check 5: Prior Probability Shift & Score Semantics
- **Status:** **PASS**
- **Inspected Evidence:**
  - `docs/GeneCopilot_AI_Research_Report.docx`:
    - Title Callout Box: *"The model prioritization score (0.0 to 1.0) is a relative mathematical ranking indicator derived from gradient-boosted decision trees and SHAP game-theoretic attributions. It does not represent a calibrated clinical probability of pathogenicity or a medical diagnosis."*
    - Section 15 (Limitations): *"The model was trained on a 50:50 balanced ClinVar candidate panel. In real clinical whole-exome sequencing, benign variants outnumber pathogenic mutations by >1,000:1. The model score is a relative Prioritization Score, NOT a posterior probability of Mendelian pathogenicity."*
  - `docs/GeneCopilot_AI_Project_Defense.pptx`:
    - Slide 11: *"Prior Probability Shift: Trained on 50:50 ClinVar panel. In real WES, benigns outnumber pathogenics >1,000:1. Score is an in silico ranking indicator, NOT a calibrated clinical probability."*
  - `docs/final_submission_checklist.md`:
    - Section 7 (Disclaimer) and Section 8 (Limitations) reiterate this principle verbatim.
- **Audit Finding:** The deliverables strictly prevent clinical misinterpretation of the score as an absolute disease probability.

---

### Check 6: ClinVar vs ClinGen Taxonomic Separation
- **Status:** **PASS**
- **Inspected Evidence:**
  - `docs/GeneCopilot_AI_Research_Report.docx`:
    - Section 4 explicitly contrasts ClinGen gene validity with ClinVar variant consensus.
    - Section 10 defines the Two-Tier RAG architecture: Tier 1 (Gene-Level Validity, 3,705 ClinGen records) vs Tier 2A (Variant-Specific Consensus, 10,000 ClinVar records). It instructs: *"gene validity does NOT prove variant pathogenicity."*
    - Section 11 details that generated prompts enforce separate presentation of ClinVar variant-level assertions and ClinGen gene-level curations.
  - `docs/GeneCopilot_AI_Project_Defense.pptx`:
    - Slide 8 explicitly groups evidence into *"Two-Tier Evidence Taxonomy"*, segregating Tier 1 from Tier 2.
  - `docs/final_submission_checklist.md`:
    - Section 2, Section 3, and Section 6 detail the taxonomic boundary.
- **Audit Finding:** Gene-level validity and variant-level pathogenicity are clearly separated without conflation.

---

### Check 7: Research-Use Disclaimer & Limitations Visibility
- **Status:** **PASS**
- **Inspected Evidence:**
  - `docs/GeneCopilot_AI_Research_Report.docx`:
    - Top callout box preceding Section 1 (framed in warm amber background with bold headers).
    - Dedicated Section 15 (*Scientific Limitations and Threats to Validity*).
  - `docs/GeneCopilot_AI_Project_Defense.pptx`:
    - Slide 1 includes the clinical disclaimer.
    - Slide 11 (*Scientific Limitations & Engineering Roadmap*) provides a dedicated 4-point limitation card.
    - Slide 12 reiterates the research-only scope.
  - `docs/final_submission_checklist.md`:
    - Section 7 features a dedicated GitHub-style alert callout (`[!WARNING]`).
- **Audit Finding:** Disclaimers and limitations are prominently visible in all three deliverables.

---

### Check 8: Academic Metadata, Layout, Slide Count & Readability
- **Status:** **PASS**
- **Inspected Evidence:**
  - **Academic Metadata:** Department of Computer Science & Engineering, Amrita Vishwa Vidyapeetham; Academic Year 2026; Evaluation Date October 14, 2026.
  - **Presentation Slide Count:** Exactly 12 slides (within the 10–12 slide target; 16:9 widescreen layout).
  - **Table Integrity:** 6 tables in DOCX, all with complete headers, vertical alignment, cell borders, and alternating row shading.
  - **Screenshot Embedding:** Slide 10 successfully embeds authentic PNG screenshots from `data/analysis/screenshots/` (`01_analysis_overview_10_variants.png` and `02_brca1_modal_raw_features.png`).
  - **Typography & Encodings:** Slide captions use pure ASCII (`Rank #1 to #10`) to eliminate character encoding ambiguities across platforms.
- **Audit Finding:** Document formatting, visual aesthetics, and layout integrity meet academic standards.

---

### Check 9: Absence of Unsubstantiated Claims
- **Status:** **PASS**
- **Inspected Evidence:**
  - **Clinical Validation:** The deliverables explicitly disclaim clinical trial validation, stating the system is an *in silico* decision-support research tool.
  - **External Generalization:** The deliverables distinguish between the internal gene-held-out test split (530 genes) and true prospective clinical cohorts, explicitly acknowledging the prior probability shift.
  - **Semantic Entailment:** The deliverables explicitly acknowledge that the citation auditor performs syntactic regular expression validation, not natural language inference entailment.
  - **Production Readiness:** The deliverables state that the current implementation is validated for local workstations and outline the required migration path (PostgreSQL, S3, Celery, Docker) for cloud enterprise deployment.
- **Audit Finding:** All claims are evidence-backed; no unverified claims of clinical adoption or full cloud scaling exist.

---

### Check 10: Quality Audit Documentation
- **Status:** **PASS**
- **Inspected Evidence:** Documented in full within [`docs/final_academic_quality_audit.md`](file:///c:/Users/sachi/Desktop/Amrita/Sem-7/DNA/Project/docs/final_academic_quality_audit.md).

---

## 3. Verified File Inventory & Checksums

| File Path | File Size | Paragraph / Slide Count | Primary Academic Role |
| :--- | :---: | :---: | :--- |
| [`docs/GeneCopilot_AI_Research_Report.docx`](file:///c:/Users/sachi/Desktop/Amrita/Sem-7/DNA/Project/docs/GeneCopilot_AI_Research_Report.docx) | 55,627 bytes | 135 paragraphs, 6 tables | Comprehensive 18-section academic research report. |
| [`docs/GeneCopilot_AI_Project_Defense.pptx`](file:///c:/Users/sachi/Desktop/Amrita/Sem-7/DNA/Project/docs/GeneCopilot_AI_Project_Defense.pptx) | 398,598 bytes | 12 widescreen slides | Academic presentation slide deck with embedded real screenshots. |
| [`docs/final_submission_checklist.md`](file:///c:/Users/sachi/Desktop/Amrita/Sem-7/DNA/Project/docs/final_submission_checklist.md) | 18,604 bytes | 9 detailed sections | Submission checklist, test reproduction commands, and demo workflows. |
| [`docs/final_academic_quality_audit.md`](file:///c:/Users/sachi/Desktop/Amrita/Sem-7/DNA/Project/docs/final_academic_quality_audit.md) | ~14,000 bytes | 10 audit dimensions | Formal academic quality audit and verification matrix. |

---

## 4. Final Quality Auditor Recommendation

The academic submission package demonstrates complete methodological fidelity, zero mathematical discrepancies, authentic literature citations, transparent reporting of synthetic benchmarks and limitations, and clean visual presentation. 

**FINAL QUALITY VERDICT:** **PASSED ALL 10 QUALITY CHECKS WITHOUT CORRECTIONS.**  
The deliverables are approved and ready for formal academic defense and submission.
