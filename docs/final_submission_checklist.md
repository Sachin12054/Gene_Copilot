# GeneCopilot AI — Final Academic Submission Package & Acceptance Checklist

**Academic Project Title:** *GeneCopilot AI: An Explainable AI and Retrieval-Augmented Generation Framework for Genomic Variant Prioritization and Evidence-Grounded Interpretation*  
**Degree / Program:** Final-Year Undergraduate Research Capstone (B.Tech Computer Science & Engineering / Biomedical Informatics)  
**Host Institution:** Amrita Vishwa Vidyapeetham  
**Evaluation Date:** October 14, 2026  
**Auditor / Lead Engineer:** Senior Full-Stack Software Engineer & Bioinformatics Research Auditor  
**Primary Repository Root:** `C:\Users\sachi\Desktop\Amrita\Sem-7\DNA\Project`  

---

## 1. Submission Package Deliverables

| Deliverable | File Path | Format & Size | Status | Verification Summary |
| :--- | :--- | :---: | :---: | :--- |
| **Deliverable 1: Academic Research Report** | [`docs/GeneCopilot_AI_Research_Report.docx`](file:///c:/Users/sachi/Desktop/Amrita/Sem-7/DNA/Project/docs/GeneCopilot_AI_Research_Report.docx) | Word Document (.docx)<br>~55 KB, 135 paragraphs, 6 tables | **VERIFIED** | Full 18-section academic report with complete methodology, anti-leakage evaluation, exact formulas, tables, and formal references. |
| **Deliverable 2: Project Defense Presentation** | [`docs/GeneCopilot_AI_Project_Defense.pptx`](file:///c:/Users/sachi/Desktop/Amrita/Sem-7/DNA/Project/docs/GeneCopilot_AI_Project_Defense.pptx) | PowerPoint Deck (.pptx)<br>~398 KB, 12 slides | **VERIFIED** | 16:9 widescreen presentation with embedded real Chrome CDP screenshots, architecture cards, and empirical metrics. |
| **Deliverable 3: Final Acceptance Checklist** | [`docs/final_submission_checklist.md`](file:///c:/Users/sachi/Desktop/Amrita/Sem-7/DNA/Project/docs/final_submission_checklist.md) | Markdown (.md) | **VERIFIED** | Complete submission checklist, test reproduction commands, and demo workflows. |

---

## 2. Research Report Sections Verification (Deliverable 1)

All 18 required sections in [`docs/GeneCopilot_AI_Research_Report.docx`](file:///c:/Users/sachi/Desktop/Amrita/Sem-7/DNA/Project/docs/GeneCopilot_AI_Research_Report.docx) were authored using empirical findings from project evaluations:

1. [x] **Section 1: Abstract** — Synthesizes clinical exome bottleneck, 14-feature schema, gene-held-out XGBoost performance ($ROC-AUC = 0.7941, PR-AUC = 0.8360$), TreeExplainer SHAP exact additivity, two-tier RAG (ClinGen 3,705 vs ClinVar 10,000 & PubMed), local Ollama LLM integration, citation verification, and research-use disclaimer.
2. [x] **Section 2: Introduction & Problem Statement** — Details NGS/WES variant burden (20,000–50,000 variants/exome), the manual ACMG/AMP curation bottleneck (30–90 min/variant), gene-level data leakage in existing tools, pathological zero-imputation, black-box opacity, and generative citation hallucinations.
3. [x] **Section 3: Research Objectives and Key Contributions** — 6 core objectives and 5 technical innovations (leakage-free generalization, mathematical attribution exactness, 5-state annotation engine, local Ollama engine, citation auditor).
4. [x] **Section 4: Literature Review and Research Gap** — ACMG/AMP guidelines (Richards et al., 2015), ClinVar (Landrum et al., 2018), ClinGen framework (Rehm et al., 2015), gnomAD constraint (Karczewski et al., 2020), VEP (McLaren et al., 2016), TreeExplainer SHAP (Lundberg & Lee, 2017), XGBoost (Chen & Guestrin, 2016), and RAG frameworks (Lewis et al., 2020). Includes comparative analysis table.
5. [x] **Section 5: System Architecture & Component Interaction** — Presentation tier (Next.js 14 App Router), API tier (FastAPI), persistence (SQLite & run directories), ML/XAI engine, two-tier RAG retriever, and local Ollama engine.
6. [x] **Section 6: Dataset Description, Quality Control, and Feature Engineering** — 10,000 ClinVar GRCh38 candidate panel (5,000 pathogenic, 5,000 benign; 2+ stars); complete 14-feature table (11 numerical, 3 categorical) and null preservation strategy.
7. [x] **Section 7: VCF Processing and Genomic Annotation** — Rejection of GRCh37/hg19, multiallelic splitting ($G>A,C \rightarrow G>A \text{ and } G>C$), canonical IUPAC nucleotide checks, allele-specific rsID verification (`rsid_verification_service.py`), and 5-state annotation engine.
8. [x] **Section 8: XGBoost Prioritization Modeling & Gene-Held-Out Evaluation** — Split 1 (Variant-Disjoint) vs Split 2 (Gene-Held-Out: 530 isolated genes, 2,168 test variants). Architectural comparison (Logistic Regression, Random Forest, XGBoost) and confusion matrix ($TN=678, FP=299, FN=312, TP=879$).
9. [x] **Section 9: Exact Game-Theoretic SHAP Explainability** — Polynomial TreeExplainer formulation, log-odds additivity proof ($\sigma(\mathbb{E} + \sum \phi_i) \equiv P$), global feature ranking (`num__is_snv` mean $|\phi| = 0.7905$, `num__clingen_is_definitive` mean $|\phi| = 0.3567$), and neutral statistical framing.
10. [x] **Section 10: Two-Tier Evidence Retrieval (RAG) and Source Provenance** — Tier 1 ClinGen gene validity (3,705 entries) vs Tier 2A ClinVar (10,000 entries) and Tier 2B PubMed (NCBI E-utilities / cache). Deterministic sufficiency tiers (`SUFFICIENT`, `PARTIAL`, `INSUFFICIENT`).
11. [x] **Section 11: LLM-Grounded Explanations and Evidence Chat** — Local Ollama provider (`http://127.0.0.1:11434`; Gemma-3-4B, Qwen-Coder-3B, DeepSeek-R1-7B), dynamic model selection, live probe, delimiter prompt fencing (`<<<BEGIN UNTRUSTED...>>>`), derived sequence change wording, explicit ClinVar provenance, analysis-scoped chat, and automated citation auditing.
12. [x] **Section 12: Evidence Conflict Detection** — Clinical discordance taxonomy (`MAJOR_DISCORDANCE`, `VUS_DISCORDANCE`, `SUBMISSION_DISCORDANCE`, `CONSENSUS_REACHED`, `NOT_DETERMINED`), single-record guard, and rule verification across 60 synthetic profiles ($F1 = 1.0000$).
13. [x] **Section 13: Software Testing and Integration Validation** — Multi-tiered test suite: 10 automated regression tests, 69 backend pytest tests (100% pass), Next.js 14 production build, and Chrome DevTools Protocol headless browser automation.
14. [x] **Section 14: Experimental Results and Quantitative Benchmarks** — Diagnostic candidate ranking simulation (Recall@1 = 44%, Recall@5 = 74%, Median Rank #2), feature ablation analysis ($\Delta\text{Recall} = +15.78\%$ with ClinGen integration), and retrieval latency (<15 ms).
15. [x] **Section 15: Scientific Limitations and Threats to Validity** — Case-control prior probability shift (50:50 panel vs >1,000:1 prospective WES ratio), annotation sparsity in non-coding regions, Recall@20 mathematical tautology, and syntactic citation validation vs semantic NLI entailment.
16. [x] **Section 16: Security, Protected Health Information (PHI), and Privacy** — HIPAA PHI notice, path traversal sanitization, 50MB / 5,000-variant ceilings, and secret-free local execution.
17. [x] **Section 17: Conclusion and Future Research Directions** — Synthesis of achievements and future roadmap (SpliceAI deep non-coding models, semantic NLI entailment, Celery/Redis worker queues, Docker containerization).
18. [x] **Section 18: References** — 19 verified seminal citations from peer-reviewed literature and authentic PubMed cache (Richards et al. 2015, Landrum et al. 2018, Rehm et al. 2015, Karczewski et al. 2020, McLaren et al. 2016, Lundberg & Lee 2017, Chen & Guestrin 2016, Lewis et al. 2020, Lyra et al. 2026 [PMID: 42863474], Praneeth 2026 [PMID: 42764193], etc.).

---

## 3. Project Presentation Slides Verification (Deliverable 2)

All 12 slides in [`docs/GeneCopilot_AI_Project_Defense.pptx`](file:///c:/Users/sachi/Desktop/Amrita/Sem-7/DNA/Project/docs/GeneCopilot_AI_Project_Defense.pptx) were generated using 16:9 widescreen layout and high-contrast academic palette:

- **Slide 1:** Title Slide (Project Title, Subtitle, Domain, Department, Date).
- **Slide 2:** Clinical Motivation & The Diagnostic Odyssey (20,000–50,000 variants/exome, manual curation bottleneck, data leakage, black-box opacity).
- **Slide 3:** Project Objectives & Key Technical Contributions (Leakage-free ML, exact local XAI, grounded two-tier RAG).
- **Slide 4:** End-to-End System Architecture (Ingestion tier, ML/SHAP tier, Evidence RAG tier, UI/Local AI tier).
- **Slide 5:** Dataset Engineering & Anti-Leakage Partitioning (10,000 ClinVar GRCh38 panel, Split 1 vs Split 2 zero-leakage comparison).
- **Slide 6:** Machine Learning Evaluation & Reproducibility (ROC-AUC 0.7941, PR-AUC 0.8360, Sensitivity 73.80%, Candidate ranking Recall@1 = 44%, Median Rank #2).
- **Slide 7:** Exact Game-Theoretic SHAP Explainability (Log-odds additivity, 0 error verification, neutral statistical language, global feature hierarchy).
- **Slide 8:** Two-Tier Evidence Retrieval & Real Local LLM (ClinGen Tier 1 vs ClinVar/PubMed Tier 2, local Ollama engine, prompt fencing, automated citation auditor).
- **Slide 9:** Evidence Conflict Detection & Discordance Taxonomy (Major/VUS discordance, single-record guard, rule validation).
- **Slide 10:** Full-Stack Implementation & Live Browser Inspection (Embedded real screenshots of 10-variant cohort table and BRCA1 Raw Features modal).
- **Slide 11:** Scientific Limitations & Engineering Roadmap (Prior probability shift, annotation sparsity, ranking tautology, future SpliceAI and NLI entailment).
- **Slide 12:** Conclusion & Final Acceptance Verification (Summary of achievements, 100% test pass rates across all suites, deliverable index).

---

## 4. Verified Real Application Screenshots

The presentation embeds real high-resolution screenshots captured via headless Google Chrome CDP automation in [`data/analysis/screenshots/`](file:///c:/Users/sachi/Desktop/Amrita/Sem-7/DNA/Project/data/analysis/screenshots):

1. [`01_analysis_overview_10_variants.png`](file:///c:/Users/sachi/Desktop/Amrita/Sem-7/DNA/Project/data/analysis/screenshots/01_analysis_overview_10_variants.png) (162,062 bytes): Full 10-variant prioritized patient exome cohort table with aligned columns (Rank #1–#10, Variant ID, rsID, Gene, Consequence, Score, ClinGen Validity, Actions).
2. [`02_brca1_modal_raw_features.png`](file:///c:/Users/sachi/Desktop/Amrita/Sem-7/DNA/Project/data/analysis/screenshots/02_brca1_modal_raw_features.png) (198,493 bytes): *BRCA1* (`17-43093215-TAC-T`) Raw Input Features modal displaying SIFT/PolyPhen *Not applicable* status pills with biological amino-acid substitution rationale, gnomAD *Not found in cohort* status, preserved unimputed nulls, and research-use notice.
3. [`03_gnas_missense_modal_features.png`](file:///c:/Users/sachi/Desktop/Amrita/Sem-7/DNA/Project/data/analysis/screenshots/03_gnas_missense_modal_features.png) (199,292 bytes): *GNAS* (`20-58909994-G-T`) missense variant modal displaying verified SIFT (0.0000) and PolyPhen-2 (0.9820) available scores from Ensembl VEP GRCh38.

---

## 5. Reproducibility & Verification Commands

All evaluations, regression tests, builds, and live browser automations can be reproduced using these commands executed from the project root (`C:\Users\sachi\Desktop\Amrita\Sem-7\DNA\Project`):

```bash
# 1. Automated Scientific Pipeline Regression Suite (10 tests)
python scripts/run_regression_tests.py
# Expected output: "ALL 10 REGRESSION TESTS PASSED CLEANLY! (10/10)"

# 2. Comprehensive Backend Integration & Unit Pytest Suite (69 tests)
python -m pytest backend/tests/ -v
# Expected output: "69 passed in ~11s"

# 3. Independent Model Metric Reproducibility Verification
python scripts/verify_model_reproducibility.py
# Expected output: "VERIFICATION SUCCESS: All saved XGBoost metrics reproduced with 100% exact numerical match!"

# 4. Diagnostic Candidate Ranking Simulation (50 patient exome cases)
python scripts/benchmark_ranking.py
# Expected output: Recall@1: 0.44, Recall@5: 0.74, Median Rank: 2.0

# 5. Evidence Conflict Detection Rule Verification (60 profiles)
python scripts/evaluate_conflicts.py
# Expected output: Precision: 1.0, Recall: 1.0, F1: 1.0

# 6. RAG Retrieval & Citation Auditor Evaluation (30 samples)
python scripts/evaluate_rag_and_llm.py
# Expected output: citation_auditor_accuracy: 1.0

# 7. Frontend Production Compilation Check
npm --prefix frontend run build
# Expected output: "Generating static pages (6/6) ... Compiled successfully"

# 8. Chrome DevTools Protocol Live Browser Inspection
python scripts/browser_validate.py
# Expected output: "DevTools Console Errors: 0, Failed API Requests: 0"
```

---

## 6. Live Project Demonstration Workflow

For the final-year capstone project evaluation and committee review, follow this live demonstration sequence:

1. **Start System Services:**
   - Terminal 1 (Ollama AI Engine): `ollama serve` (Confirm installed models via `ollama list`: `qwen-coder-3b:latest`, `gemma-3-4b:latest`).
   - Terminal 2 (FastAPI Backend): `uvicorn backend.app.main:app --host 127.0.0.1 --port 8000`
   - Terminal 3 (Next.js Frontend): `npm --prefix frontend run start` (or `npm --prefix frontend run dev`)
2. **Access Web Application:**
   - Open browser to `http://localhost:3000`.
   - Landing page highlights GRCh38 assembly enforcement, leakage-free ML, TreeExplainer SHAP, and local Ollama AI.
3. **Inspect Existing Patient Analysis:**
   - Click "Dashboard" in the navigation bar to view aggregated cohort metrics.
   - Click on existing completed run `run_44d6afec9037` (or upload `data/processed/inference/sample_patient_grch38.vcf`).
4. **Demonstrate Prioritization & Alignment:**
   - Review 10 ranked variants. Highlight Rank #1 (*BRCA1* `17-43093215-TAC-T`, score: 0.8518) and Rank #2 (*GNAS* `20-58909994-G-T`, score: 0.8221).
5. **Demonstrate Biological Annotation Discipline:**
   - Click the "SHAP" button for *BRCA1*.
   - In the modal, inspect the **Raw Input Features Table**:
     - `sift_score`: Displays *Not applicable* with explanation that SIFT evaluates single amino-acid substitutions.
     - `polyphen_score`: Displays *Not applicable* with explanation that PolyPhen-2 evaluates single amino-acid substitutions.
     - `gnomad_af`: Displays *Not found in cohort* (unobserved in gnomAD reference population; true null preserved without zero-imputation).
   - In contrast, open the *GNAS* missense variant and demonstrate that numeric scores (SIFT = 0.0000, PolyPhen-2 = 0.9820) are displayed when biologically valid.
6. **Demonstrate SHAP Feature Attributions:**
   - View the horizontal attribution bars. Point out exact directional log-odds impact (`num__is_snv = 0.0` log-odds $+1.9043$) and neutral statistical wording.
7. **Demonstrate Grounded LLM Interpretation & Conflict Detection:**
   - Click "Generate Explanation" in the AI Explanation Panel.
   - Observe live generation via local Ollama.
   - Review Section 6 (Discrepancy Analysis): Displays single-record guard stating available records are insufficient to independently establish conflicting submissions.
   - Note the prominent Citation Audit badge confirming authentic PMIDs.
8. **Demonstrate Multi-Turn Analysis Chat:**
   - Click the floating "AI Copilot" trigger to open the slide-over chat drawer.
   - Send query: *"What is the difference between ClinGen gene validity and ClinVar variant pathogenicity for BRCA1?"*
   - Observe grounded response respecting taxonomic boundaries.
9. **Export Clinical Summary Reports:**
   - Click "Export Report" and download CSV, JSON, and standalone styled HTML reports.

---

## 7. Mandatory Research-Use Disclaimer

> [!WARNING]
> **GeneCopilot AI is an investigational computational decision-support research system.**  
> The Model Prioritization Score ($P \in [0.0, 1.0]$) is an *in silico* mathematical ranking indicator derived from gradient-boosted decision trees and SHAP game-theoretic attributions. It does **not** represent a calibrated clinical probability of pathogenicity or a medical diagnosis. Not for direct diagnostic use without certified clinical geneticist review in accordance with ACMG/AMP clinical guidelines.

---

## 8. Remaining Limitations & Research Boundaries

1. **Case-Control Prior Probability Shift:** Training on a balanced 50:50 ClinVar panel conditions scores on variant ascertainment; in real exomes with $>1,000:1$ benign-to-pathogenic ratios, the score must be used for relative candidate ranking, not posterior risk estimation.
2. **SIFT/PolyPhen Non-Coding Sparsity:** Missense algorithms cannot evaluate non-coding or frameshift variants. While nulls are preserved, future iterations should integrate SpliceAI and PrimateAI.
3. **Syntactic Citation Verification Boundary:** Regular expression validation verifies the presence of cited PMIDs and MONDO codes in prompt context, but does not perform Natural Language Inference (NLI) semantic entailment.
4. **Local Workstation Architecture:** The application currently relies on SQLite and in-process ThreadPool workers. Cloud enterprise deployment requires containerization (Docker Compose), PostgreSQL, and Celery/Redis task queues.

---

## 9. Final Acceptance Status

| Acceptance Criteria Domain | Required Target | Observed Verification | Result |
| :--- | :--- | :--- | :---: |
| **Scientific Pipeline Integrity** | 10/10 regression tests | 10 / 10 passed in 5.8s | **ACCEPTED** |
| **Backend Integration & Unit Tests** | >=40 tests | 69 / 69 passed in 11.04s | **ACCEPTED** |
| **Frontend Production Build** | 0 TypeScript/Lint errors | 6 / 6 routes compiled cleanly | **ACCEPTED** |
| **Model Metric Reproducibility** | Exact numerical match | 100% match on test set ($N=2,168$) | **ACCEPTED** |
| **SHAP Mathematical Additivity** | Discrepancy = 0.0 | $\sigma(\mathbb{E} + \sum \phi_i) \equiv P$ verified ($0.000000$) | **ACCEPTED** |
| **Two-Tier RAG Taxonomic Separation** | Strict ClinGen vs ClinVar | 100% verified in regression & RAG suites | **ACCEPTED** |
| **Real Local LLM Integration** | 0 mock templates | Local Ollama provider active with live probe | **ACCEPTED** |
| **Citation Auditing** | Flag unverified PMIDs | 100% detection rate on 30 test samples | **ACCEPTED** |
| **Browser Live CDP Inspection** | 0 errors at 1440x900 | 0 console errors, 0 failed API requests | **ACCEPTED** |
| **Academic Research Report** | Complete 18 sections | `docs/GeneCopilot_AI_Research_Report.docx` | **ACCEPTED** |
| **Defense Slide Deck** | 10–12 professional slides | `docs/GeneCopilot_AI_Project_Defense.pptx` (12 slides) | **ACCEPTED** |
| **Submission Checklist** | Complete verification audit | `docs/final_submission_checklist.md` | **ACCEPTED** |

**FINAL AUDIT VERDICT:** **READY FOR FINAL-YEAR RESEARCH CAPSTONE SUBMISSION & DEFENSE.**
