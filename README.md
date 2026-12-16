# GeneCopilot AI: An Explainable AI and Retrieval-Augmented Generation Framework for Genomic Variant Prioritization and Evidence-Grounded Interpretation

[![Python 3.12](https://img.shields.io/badge/Python-3.12.10-blue.svg)](https://www.python.org/)
[![FastAPI](https://img.shields.io/badge/FastAPI-0.110+-009688.svg)](https://fastapi.tiangolo.com/)
[![Next.js 14](https://img.shields.io/badge/Next.js-14.2.35-black.svg)](https://nextjs.org/)
[![TypeScript 5.6](https://img.shields.io/badge/TypeScript-5.6-blue.svg)](https://www.typescriptlang.org/)
[![Genome Assembly](https://img.shields.io/badge/Genome_Assembly-GRCh38_Only-indigo.svg)](https://www.ncbi.nlm.nih.gov/grc/human)
[![Pytest](https://img.shields.io/badge/Pytest-69%2F69_Passed-brightgreen.svg)](backend/tests/)
[![Regression Suite](https://img.shields.io/badge/Regression-10%2F10_Passed-brightgreen.svg)](scripts/run_regression_tests.py)
[![License: Academic Research](https://img.shields.io/badge/License-Research_Use_Only-amber.svg)](#v-scientific-limitations-and-responsible-use)

> **Academic Capstone Project**: Department of Computer Science & Engineering, Amrita Vishwa Vidyapeetham  
> **Research Domain**: Clinical Bioinformatics, Explainable AI (XAI), and DNA Sequencing Analytics  
> **Evaluation Reference Genome**: Homo sapiens GRCh38 / hg38  

---

## Research Use Disclaimer

> [!WARNING]
> **GeneCopilot AI is an investigational computational decision-support research system designed for in-silico genomic variant prioritization and evidence exploration.**  
> It is **not** a certified medical device, in-vitro diagnostic (IVD) software, or clinical diagnostic system. The **Model Prioritization Score (0.0 to 1.0)** is an *in-silico* mathematical ranking indicator derived from gradient-boosted decision trees and game-theoretic SHAP attributions. It does **not** represent a calibrated posterior probability of Mendelian pathogenicity, a clinical risk estimate, or an automated ACMG/AMP clinical classification. All genomic findings and literature interpretations must be independently reviewed and validated by certified clinical molecular geneticists and accredited diagnostic laboratories.

---

## Table of Contents

- [A. Project Overview](#a-project-overview)
- [B. Key Features](#b-key-features)
- [C. System Architecture](#c-system-architecture)
- [D. Repository Structure](#d-repository-structure)
- [E. Technology Stack](#e-technology-stack)
- [F. Dataset and Data Provenance](#f-dataset-and-data-provenance)
- [G. Feature Engineering](#g-feature-engineering)
- [H. VCF Ingestion and Variant Validation](#h-vcf-ingestion-and-variant-validation)
- [I. Machine-Learning Methodology](#i-machine-learning-methodology)
- [J. Data Leakage and Evaluation Design](#j-data-leakage-and-evaluation-design)
- [K. Quantitative Model Results](#k-quantitative-model-results)
- [L. SHAP Explainability](#l-shap-explainability)
- [M. Genomic Evidence Retrieval and RAG Methodology](#m-genomic-evidence-retrieval-and-rag-methodology)
- [N. LLM Explanation Generation and Evidence Chat](#n-llm-explanation-generation-and-evidence-chat)
- [O. Conflict Detection and Evidence Taxonomy](#o-conflict-detection-and-evidence-taxonomy)
- [P. Benchmarking and Ablation Studies](#p-benchmarking-and-ablation-studies)
- [Q. Software Validation and Tests](#q-software-validation-and-tests)
- [R. Installation and Local Setup](#r-installation-and-local-setup)
- [S. API Reference](#s-api-reference)
- [T. User Workflow and Demonstration Guide](#t-user-workflow-and-demonstration-guide)
- [U. Example Case Study](#u-example-case-study)
- [V. Scientific Limitations and Responsible Use](#v-scientific-limitations-and-responsible-use)
- [W. Security, Privacy, and Deployment](#w-security-privacy-and-deployment)
- [X. Reproducibility Checklist and Experiment Artifacts](#x-reproducibility-checklist-and-experiment-artifacts)
- [Y. Future Work](#y-future-work)
- [Z. Academic Context, Credits, and Citation](#z-academic-context-credits-and-citation)

---

## A. Project Overview

### 1. Title and Scope
**GeneCopilot AI** (*An Explainable AI and Retrieval-Augmented Generation Framework for Genomic Variant Prioritization and Evidence-Grounded Interpretation*) is a full-stack, research-grade computational genomics decision-support system. It is designed to ingest human patient Variant Call Format (VCF) files mapped to GRCh38, synthesize 14 biological and sequence features, prioritize high-risk candidate mutations via gradient-boosted decision trees, generate exact game-theoretic SHAP local attributions, and retrieve multi-tiered clinical evidence from ClinGen, ClinVar, and PubMed using local generative large language models (LLMs).

### 2. The Clinical Challenge: The Diagnostic Odyssey
High-throughput Next-Generation Sequencing (NGS)—specifically Whole-Exome Sequencing (WES) and Whole-Genome Sequencing (WGS)—has become the diagnostic standard for undiagnosed rare genetic diseases and hereditary oncology. However, a single patient exome typically yields **20,000 to 50,000 raw variants**. Even after standard population frequency filtering against reference databases such as gnomAD ($AF < 0.01$), clinical geneticists are routinely confronted with **200 to 500 candidate variants** requiring manual investigation.

Under the American College of Medical Genetics and Genomics and Association for Molecular Pathology (ACMG/AMP) guidelines, manually curating a single candidate variant requires **30 to 90 minutes** of expert review across heterogeneous databases, protein structure models, and literature repositories. This curation bottleneck inflates healthcare costs and prolongs the diagnostic odyssey for patients and families.

### 3. Computational and Scientific Shortcomings in Existing Tools
Existing computational variant effect predictors (e.g., SIFT, PolyPhen-2, CADD, REVEL) and nascent biomedical AI frameworks suffer from critical failure modes:
1. **Gene-Level Data Leakage:** Most ML models partition variants randomly into train and test sets. Because variants in the same gene share identical protein domains, biological pathways, and regional constraint metrics, models memorize high-frequency disease genes (e.g., *BRCA1*, *TP53*) rather than learning generalizable principles of pathogenicity.
2. **Pathological Zero-Imputation:** Algorithms frequently substitute `0.0` for missing in-silico scores or population allele frequencies. In population genetics, a missing gnomAD frequency often signifies an ultra-rare or private mutation of elevated clinical concern; equating missingness with zero frequency distorts downstream ML feature space. Furthermore, tools like SIFT and PolyPhen-2 evaluate single amino-acid substitutions and are biologically undefined for non-coding, frameshift, or indel variants.
3. **The Black-Box Opacity Deficit:** Deep neural networks and ensemble classifiers output opaque risk probabilities without additive local explanations, preventing clinicians from discerning which molecular features drove a prediction.
4. **Hallucination and Conflation in Generative AI:** Commercial LLMs frequently hallucinate authentic-sounding PubMed IDs (PMIDs), author names, and clinical trial findings. Crucially, they routinely conflate gene-level disease validity (e.g., "*BRCA1* is definitively associated with breast cancer") with variant-level pathogenicity ("this specific *BRCA1* variant causes cancer").

### 4. The GeneCopilot AI Solution
GeneCopilot AI addresses these challenges through a unified, multidisciplinary architecture:
- **Leakage-Free Gradient Boosting:** Trained on a balanced panel of 10,000 ClinVar GRCh38 curated variants and evaluated under strict **gene-held-out cross-validation** (530 completely isolated genes; $N = 2,168$ test variants), proving genuine generalization to novel disease genes ($ROC-AUC = 0.7941, PR-AUC = 0.8360$).
- **Exact Game-Theoretic Explainability:** Local feature attributions computed via TreeExplainer SHAP satisfy the exact log-odds additivity condition ($\sigma(\mathbb{E} + \sum \phi_i) \equiv P$), framed in neutral, non-causal statistical language.
- **Biologically Disciplined Annotation Engine:** Enforces 5 canonical annotation states (`available`, `not_applicable`, `not_found`, `lookup_failed`, `not_retrieved`), explicitly explaining why substitution scores do not apply to frameshifts and strictly preserving authentic nulls.
- **Two-Tier RAG Architecture:** Strictly segregates Tier 1 ClinGen gene-disease validity (3,705 records) from Tier 2A ClinVar variant assertions (10,000 records) and Tier 2B authentic PubMed literature.
- **Privacy-Preserving Local Generative AI:** Employs a local Ollama daemon (e.g., `qwen-coder-3b`, `gemma-3-4b`, `deepseek-r1-7b`) with prompt fencing, deterministic conflict analysis, and automated post-generation citation auditing (100% test detection rate).

---

## B. Key Features

| Feature | Biological & Computational Purpose | Implementation Location | Current Implementation Scope & Limitations |
| :--- | :--- | :--- | :--- |
| **VCF Ingestion & Streaming** | Parses VCF v4.2+ files, validating structural integrity, headers, and metadata. | `backend/app/api/routes_analyses.py`<br>`scripts/vcf_inference_pipeline.py` | Streaming chunk validation with 50 MB upload limit and 5,000 variant cap per run. |
| **GRCh38 Reference Validation** | Rejects obsolete or incompatible genome assemblies (e.g., GRCh37/hg19) with explicit HTTP 400. | `scripts/vcf_inference_pipeline.py` | Validates `##reference` and `##assembly` header tags. Does not perform on-the-fly cross-assembly liftover. |
| **Multiallelic Decomposition** | Decomposes multiallelic sites (e.g., `G>A,C`) into independent biallelic candidate records. | `scripts/vcf_inference_pipeline.py` | Splits comma-separated ALT alleles, assigning unique coordinates and tracking `source_vcf_id`. |
| **Canonical Base Validation** | Audits REF and ALT alleles against standard IUPAC nucleotides (A, C, G, T, N). | `scripts/vcf_inference_pipeline.py` | Flags non-canonical characters (e.g., 'X') with explicit logging and data sanitization. |
| **Allele-Specific rsID Verification** | Verifies whether an rsID matches the exact assembly, chromosome, position, REF, and ALT allele. | `backend/app/services/rsid_verification_service.py` | Prevents false identifier inheritance across multiallelic splits; flags unverified or mismatched IDs. |
| **5-State Genomic Annotation** | Structures annotation status into 5 canonical states; explains non-applicability of missense scores. | `backend/app/services/annotation_service.py` | Preserves genuine nulls (`None`/`np.nan`) without zero-imputation; biological explanations for non-missense variants. |
| **XGBoost Variant Prioritization** | Scores deleterious potential using 14 sequence and clinical features trained on held-out genes. | `models/xgboost_gene_heldout.joblib`<br>`scripts/vcf_inference_pipeline.py` | Outputs continuous *Prioritization Score* ($P \in [0.0, 1.0]$). Not a calibrated disease probability. |
| **TreeExplainer SHAP Local XAI** | Provides exact additive feature attributions in log-odds space for every scored variant. | `scripts/vcf_inference_pipeline.py` | Satisfies $\sigma(\mathbb{E} + \sum \phi_i) \equiv P$ with zero error. Explanations framed in non-causal statistical language. |
| **ClinVar Variant Consensus (Tier 2A)** | Aggregates curated clinical assertions, review star ratings (0–4 gold stars), and submitter counts. | `data/processed/clinvar/`<br>`backend/app/services/evidence_service.py` | Cached panel of 10,000 high-confidence candidate assertions with live fallback querying. |
| **ClinGen Gene Validity (Tier 1)** | Incorporates curated gene-disease clinical validity (Definitive, Strong, Moderate, Disputed). | `data/processed/evidence/`<br>`backend/app/services/evidence_service.py` | 3,705 normalized curations. Explicitly segregated so gene validity is never equated with variant pathogenicity. |
| **PubMed Literature Retrieval (Tier 2B)** | Fetches authentic peer-reviewed biomedical literature via NCBI E-utilities Entrez API and cache. | `data/external/pubmed/`<br>`scripts/rag_evidence_retriever.py` | Queries `<GeneSymbol> <rsID>` and `<GeneSymbol> <Consequence>`. Real PMIDs, titles, and abstracts. |
| **Evidence Conflict Detection** | Analyzes multi-submitter assertions and categorizes clinical discordance into formal severity tiers. | `backend/app/services/conflict_service.py` | Deterministic classification: `MAJOR_DISCORDANCE`, `VUS_DISCORDANCE`, `CONSENSUS_REACHED`, `NOT_DETERMINED`. Single-record guard. |
| **Local Ollama LLM Integration** | Generates grounded natural-language scientific interpretations without external cloud APIs. | `backend/app/services/llm_service.py` | Connects to `http://127.0.0.1:11434`. Dynamic model discovery, live generation probe, prompt fencing. |
| **Automated Citation Auditing** | Scans LLM output for PMIDs and MONDO codes, verifying membership in the retrieved context bundle. | `backend/app/services/llm_service.py` | Flags or appends warnings for unverified identifiers. Validates syntactic presence, not semantic NLI entailment. |
| **Analysis-Scoped Research Chat** | Interactive conversational copilot scoped strictly to `(run_id, variant_id)` with session isolation. | `backend/app/services/chat_service.py`<br>`backend/app/api/routes_chat.py` | In-memory session isolation with delimiter prompt fencing against adversarial prompt injection. |
| **Interactive Frontend Explorer** | Next.js 14 App Router UI with responsive tables, modals, SHAP drawers, and status badges. | `frontend/src/` | Aligned 8-column variant table, Raw Features modal, SHAP horizontal bar charts, live probe modal. |
| **Multi-Format Provenance Reports** | Exports complete analysis runs into structured CSV, typed JSON, or standalone styled HTML reports. | `backend/app/services/report_service.py`<br>`backend/app/api/routes_reports.py` | Standalone HTML report includes embedded styling, disclaimers, timestamps, and full feature tables. |

---

## C. System Architecture

GeneCopilot AI is architected as a decoupled, multi-tiered computational system separating client-side presentation, asynchronous REST API orchestration, local relational and artifact persistence, machine learning inference, and local generative AI.

### 1. End-to-End Component Architecture

```mermaid
flowchart TD
    subgraph Client ["Frontend Tier (Next.js 14 + TypeScript)"]
        UI_Upload["VCF Upload Portal<br/>(Client-side validation)"]
        UI_Dash["Cohort Dashboard<br/>(Aggregated Metrics)"]
        UI_Table["Ranked Variant Table<br/>(Filters & Status Pills)"]
        UI_Modal["Variant Detail Modal<br/>(Raw Features & Nulls)"]
        UI_SHAP["SHAP Attribution Drawer<br/>(Log-odds Visualizer)"]
        UI_Chat["Analysis Chat Drawer<br/>(Scoped Copilot)"]
    end

    subgraph API ["Application & API Tier (FastAPI + Python 3.12)"]
        Router_Health["/api/health"]
        Router_Analyses["/api/analyses"]
        Router_Variants["/api/analyses/{id}/variants"]
        Router_Evidence["/api/analyses/{id}/evidence"]
        Router_Reports["/api/analyses/{id}/report"]
        Router_LLM["/api/analyses/{id}/explanation<br/>/api/llm/*"]
        Router_Chat["/api/analyses/{id}/chat"]
        Executor["ThreadPoolExecutor<br/>(Async Worker Pool)"]
    end

    subgraph Engines ["Computational & Analytical Engines"]
        VCF_Engine["VCF Parser & Validator<br/>(GRCh38 Assembly Check)"]
        Decomp_Engine["Multiallelic Splitter &<br/>rsID Verifier"]
        Annot_Engine["5-State Genomic<br/>Annotation Service"]
        ML_Engine["XGBoost Inference Engine<br/>(ColumnTransformer)"]
        SHAP_Engine["TreeExplainer SHAP<br/>(Exact Additivity)"]
        Conflict_Engine["Conflict Analysis Service<br/>(Discordance Taxonomy)"]
        Citation_Engine["Citation Auditor<br/>(Regex ID Validator)"]
    end

    subgraph Storage ["Local Storage & Persistence Tier"]
        DB[(SQLite Database<br/>data/genecopilot.db)]
        Runs_Disk["Run Artifact Store<br/>data/analyses/{run_id}/"]
        Model_Files["Saved Models<br/>models/*.joblib"]
        Caches["Reference Caches<br/>(ClinGen, ClinVar, PubMed, VEP)"]
    end

    subgraph Local_AI ["Local Generative AI (Ollama Daemon)"]
        Ollama_Server["Ollama HTTP Server<br/>http://127.0.0.1:11434"]
        Models_Local["Local Weights<br/>(Gemma-3-4B / Qwen-Coder-3B)"]
    end

    Client <-->|REST API / JSON| API
    Router_Analyses --> Executor
    Executor --> VCF_Engine
    VCF_Engine --> Decomp_Engine --> Annot_Engine --> ML_Engine --> SHAP_Engine
    API <--> Engines
    Engines <--> Storage
    Router_LLM <--> Conflict_Engine
    Router_LLM <--> Citation_Engine
    Router_LLM <--> Local_AI
    Router_Chat <--> Local_AI
```

### 2. End-to-End Processing Sequence Diagram

The following sequence diagram illustrates the lifecycle of a patient VCF submission, highlighting the boundary between synchronous HTTP requests, asynchronous background worker processing, and optional local LLM synthesis:

```mermaid
sequenceDiagram
    autonumber
    actor User as Clinical Researcher
    participant Frontend as Next.js 14 Frontend
    participant Backend as FastAPI REST API
    participant Worker as Background Thread Worker
    participant Storage as SQLite & Filesystem
    participant ML as XGBoost & SHAP Engines
    participant RAG as Two-Tier RAG Retriever
    participant Ollama as Local Ollama Daemon

    User->>Frontend: Select and submit patient VCF file (GRCh38)
    Frontend->>Backend: POST /api/analyses (multipart/form-data)
    Backend->>Backend: Validate file format, size (<=200 MiB), and GRCh38 header
    Backend->>Storage: Generate run_id, save raw VCF, insert record in SQLite
    Backend-->>Frontend: HTTP 202 Accepted (run_id, status: "processing")
    Frontend->>User: Display processing spinner & progress polling

    par Asynchronous Processing
        Backend->>Worker: Enqueue run_vcf_inference(vcf_path, run_id)
        Worker->>Worker: Decompose multiallelic loci (G>A,C -> G>A, G>C)
        Worker->>Worker: Validate canonical nucleotide bases
        Worker->>Worker: Execute allele-specific rsID verification (dbSNP)
        Worker->>Worker: Query VEP/gnomAD cache; preserve genuine nulls
        Worker->>Worker: Construct 14-feature matrix via ColumnTransformer
        Worker->>ML: Compute XGBoost prioritization scores (0.0 to 1.0)
        Worker->>ML: Compute TreeExplainer SHAP feature attributions
        Worker->>Storage: Write variants_ranked.json, .csv, and report.html
        Worker->>Storage: Update SQLite run status to "completed"
    end

    Frontend->>Backend: GET /api/analyses/{run_id} (Polling)
    Backend-->>Frontend: HTTP 200 OK (status: "completed", variant_count: 10)
    Frontend->>Backend: GET /api/analyses/{run_id}/variants
    Backend-->>Frontend: Return ranked variants with scores, consequences, and rsIDs
    Frontend->>User: Render 8-column prioritized variant table

    opt Detailed Investigation & Local LLM Explanation
        User->>Frontend: Click "SHAP" on candidate variant (e.g., BRCA1)
        Frontend->>Backend: GET /api/analyses/{run_id}/variants/{variant_id}
        Backend-->>Frontend: Return raw_feature_details and top SHAP contributions
        Frontend->>User: Open modal: display Raw Features table and SHAP bars
        User->>Frontend: Click "Generate Explanation"
        Frontend->>Backend: POST /api/analyses/{run_id}/variants/{variant_id}/explanation
        Backend->>RAG: Retrieve Tier 1 ClinGen validity, Tier 2 ClinVar & PubMed
        Backend->>Backend: Analyze conflict status via ConflictAnalysisService
        Backend->>Backend: Construct delimited prompt (<<<BEGIN UNTRUSTED...>>>)
        Backend->>Ollama: POST /api/generate (prompt, temperature=0.2)
        Ollama-->>Backend: Return raw synthesized interpretation text
        Backend->>Backend: Run LLMService.validate_citations() against context
        Backend-->>Frontend: Return grounded explanation, conflict report, and citation badges
        Frontend->>User: Render interpretation, discrepancy report, and citation audit
    end

    opt Multi-Turn Evidence Chat
        User->>Frontend: Open Chat Drawer and type clinical inquiry
        Frontend->>Backend: POST /api/analyses/{run_id}/chat (query, variant_id)
        Backend->>Ollama: Generate scoped response with isolated session history
        Ollama-->>Backend: Return response text
        Backend-->>Frontend: Return assistant message turn
        Frontend->>User: Display conversational answer
    end
```

---

## D. Repository Structure

```
GeneCopilot-AI/
├── backend/                             # High-performance FastAPI Python application
│   ├── app/
│   │   ├── api/                         # Modular REST API route handlers
│   │   │   ├── routes_analyses.py       # VCF upload, run status, cohort dashboard
│   │   │   ├── routes_chat.py           # Analysis- and variant-scoped conversational chat
│   │   │   ├── routes_evidence.py       # Multi-tier RAG evidence retrieval endpoints
│   │   │   ├── routes_health.py         # System health, model readiness, assembly checks
│   │   │   ├── routes_llm.py            # Grounded AI explanations, conflicts, Ollama probe
│   │   │   ├── routes_reports.py        # Standalone CSV, JSON, and HTML report exports
│   │   │   └── routes_variants.py       # Ranked variant tables, raw feature details, SHAP
│   │   ├── services/                    # Core computational business logic
│   │   │   ├── annotation_service.py    # 5-state genomic annotation and biological rationale
│   │   │   ├── chat_service.py          # Scoped multi-turn chat management and session isolation
│   │   │   ├── conflict_service.py      # Clinical discordance analysis and single-record guard
│   │   │   ├── evidence_service.py      # Two-Tier RAG evidence retrieval and sufficiency tiers
│   │   │   ├── llm_service.py           # Local Ollama provider, prompt fencing, citation auditor
│   │   │   ├── report_service.py        # Multi-format report generation (CSV, JSON, styled HTML)
│   │   │   └── rsid_verification_service.py # Allele-specific rsID validation against dbSNP
│   │   ├── storage/
│   │   │   └── database.py              # SQLite connection, schema creation, run repository
│   │   ├── config.py                    # Paths, limits, Ollama settings, security guardrails
│   │   ├── main.py                      # Application entrypoint with CORS & lifespan DB init
│   │   └── schemas.py                   # Pydantic v2 data models for API requests/responses
│   ├── tests/                           # Comprehensive Pytest test suite (69 tests)
│   │   ├── test_backend.py              # API lifecycle, VCF upload, path traversal, 404s
│   │   ├── test_conflict_service.py     # Discordance taxonomy rules (Major, VUS, Concordant)
│   │   ├── test_evidence_edge_cases.py  # Irrelevant genes, deduplication, sufficiency tiers
│   │   ├── test_genomic_annotations.py  # 5 canonical annotation states, null preservation
│   │   ├── test_llm_and_chat.py         # Real Ollama transport, probe, prompt fencing, chat
│   │   ├── test_rsid_verification.py    # Multiallelic decomposition, allele-specific rsID checks
│   │   └── test_validation_audit.py     # Derived sequence changes, neutral SHAP, disclaimers
│   └── requirements.txt                 # Backend Python package dependencies
├── frontend/                            # Modern Next.js 14 App Router web portal
│   ├── src/
│   │   ├── app/                         # Pages: /, /dashboard, /upload, /analyses/[id]
│   │   ├── components/                  # Reusable UI components
│   │   │   ├── AnalysisChatDrawer.tsx   # Scoped slide-over conversational copilot
│   │   │   ├── ConflictBadge.tsx        # Severity-coded pill for clinical discordance
│   │   │   ├── ExplanationPanel.tsx     # Grounded AI interpretation generator & citation view
│   │   │   ├── Footer.tsx               # Global footer with persistent research disclaimer
│   │   │   ├── Navbar.tsx               # Navigation, LLM status badge, model selector modal
│   │   │   └── VariantDetailModal.tsx   # Raw Features table, status pills, SHAP visualizer
│   │   ├── lib/
│   │   │   └── api.ts                   # Typed API client functions for all backend endpoints
│   │   └── types/
│   │       └── index.ts                 # TypeScript interfaces for variants, features, evidence
│   ├── package.json                     # Frontend dependencies and Next.js scripts
│   ├── tailwind.config.js               # Tailwind CSS theme configuration
│   └── tsconfig.json                    # TypeScript compiler options
├── models/                              # Trained machine learning and preprocessor artifacts
│   ├── xgboost_gene_heldout.joblib      # Primary XGBoost model (trained on gene-held-out split)
│   ├── preprocessor_gene_heldout.joblib # ColumnTransformer (11 numerical, 3 categorical features)
│   ├── random_forest_gene_heldout.joblib# Baseline Random Forest model for comparison
│   ├── logistic_regression_gene_heldout.joblib # Baseline Logistic Regression model
│   ├── ablation_without_is_snv.joblib   # Ablation study artifact (trained without is_snv)
│   └── preprocessor_without_is_snv.joblib # Preprocessor for is_snv ablation
├── data/                                # Data stores, caches, and analysis outputs
│   ├── genecopilot.db                   # SQLite relational database (run metadata, chat turns)
│   ├── analyses/                        # Isolated per-run directories (<run_id>/)
│   ├── external/pubmed/                 # Authentic PubMed articles and query cache
│   ├── processed/
│   │   ├── annotations/                 # VEP and gnomAD frequency caches
│   │   ├── clinvar/                     # 10,000 ClinVar candidate dataset (Parquet)
│   │   ├── evidence/                    # 3,705 normalized ClinGen gene-disease curations
│   │   └── inference/                   # Sample VCF files (GRCh38 valid & GRCh37 rejected)
│   └── analysis/                        # Authoritative empirical benchmark evaluation reports
│       ├── evaluation_metrics.json      # Saved quantitative metrics (ROC-AUC, PR-AUC, CM)
│       ├── final_model_evaluation.md    # Primary model evaluation report
│       ├── ranking_benchmark_evaluation.md # 50-case candidate ranking simulation report
│       ├── conflict_detection_evaluation.md # 60-profile conflict rule verification report
│       ├── rag_evaluation.md            # RAG retrieval latency and coverage report
│       ├── llm_grounding_evaluation.md  # Citation auditor accuracy and safety report
│       ├── final_validation_report.md   # Headless Chrome DevTools Protocol inspection report
│       └── screenshots/                 # High-resolution real UI screenshots
├── scripts/                             # Verification, benchmark, and inference scripts
│   ├── run_regression_tests.py          # 10 automated scientific regression tests
│   ├── verify_model_reproducibility.py  # 100% exact numerical metric verification script
│   ├── benchmark_ranking.py             # 50-case candidate ranking benchmark simulation
│   ├── evaluate_conflicts.py            # 60-profile conflict detection rule evaluation
│   ├── evaluate_rag_and_llm.py          # RAG retrieval & citation auditor evaluation harness
│   ├── browser_validate.py              # Chrome DevTools Protocol headless browser automation
│   ├── vcf_inference_pipeline.py        # Core standalone VCF parsing, inference, and SHAP pipeline
│   ├── rag_evidence_retriever.py        # Two-tier evidence retrieval from ClinGen, ClinVar, PubMed
│   └── generate_academic_deliverables.py# Generates formal DOCX report and PPTX slide deck
├── docs/                                # Formal academic research and defense deliverables
│   ├── GeneCopilot_AI_Research_Report.docx # Complete 18-section academic research report
│   ├── GeneCopilot_AI_Project_Defense.pptx # 12-slide widescreen project defense presentation
│   ├── final_submission_checklist.md    # Acceptance criteria matrix, commands, demo guide
│   └── final_academic_quality_audit.md  # 10-point academic quality audit report
├── .env.example                         # Environment configuration template
├── requirements.txt                     # Root-level Python dependencies
└── README.md                            # Comprehensive master project documentation
```

---

## E. Technology Stack

All software versions and packages documented below reflect the active, verified project configuration:

| Component / Library | Exact Version | Primary Role in System | Deployment Location |
| :--- | :---: | :--- | :--- |
| **Python** | `3.12.10` | Core backend runtime, data pipelines, ML inference | Server / Backend (`.venv`) |
| **FastAPI** | `>=0.110.0` | Asynchronous high-performance REST API framework | Backend (`backend/app/`) |
| **Uvicorn** | `>=0.28.0` | ASGI server for FastAPI execution | Backend (`uvicorn`) |
| **Pydantic** | `>=2.6.0` | Typed data modeling, request validation, schemas | Backend (`backend/app/schemas.py`) |
| **scikit-learn** | `1.8.0` | Data preprocessing (`ColumnTransformer`, imputers, one-hot encoders) | Backend / ML (`models/`) |
| **XGBoost** | `>=2.0.0` | Gradient-boosted decision trees for variant prioritization | Backend / ML (`models/`) |
| **SHAP** | `>=0.45.0` | TreeExplainer exact additive game-theoretic attributions | Backend / ML (`scripts/`) |
| **pandas** | `>=2.2.0` | Tabular feature processing and candidate dataset management | Backend / Scripts |
| **NumPy** | `>=1.26.0` | Numerical array operations and metric evaluations | Backend / Scripts |
| **PyArrow** | `>=15.0.0` | High-throughput columnar Parquet storage reader | Backend / Storage |
| **SQLite** | `3` | Relational storage for run metadata, history, and chat | Local Database (`data/genecopilot.db`) |
| **Next.js** | `14.2.35` | React framework with App Router for UI presentation | Frontend (`frontend/`) |
| **React** | `18.3.1` | Declarative component rendering and state management | Frontend (`frontend/src/`) |
| **TypeScript** | `5.6.3` | Static typing across all UI components and API clients | Frontend (`frontend/`) |
| **Tailwind CSS** | `3.4.14` | Utility-first CSS styling and responsive layout system | Frontend (`frontend/`) |
| **Lucide React** | `0.454.0` | Accessible iconography for clinical UI elements | Frontend (`frontend/src/`) |
| **Ollama** | `Local Daemon` | Local LLM inference engine (`http://127.0.0.1:11434`) | Local AI Service (`ollama serve`) |
| **Pytest** | `9.1.1` | Comprehensive unit, API, and integration test runner | Backend Tests (`backend/tests/`) |

---

## F. Dataset and Data Provenance

### 1. Primary Training Candidate Panel
The machine learning prioritization model was trained on an curated panel of **10,000 ClinVar candidate variants** mapped to the GRCh38 human genome assembly, stored in Apache Parquet format at [`data/processed/clinvar/clinvar_training_candidates.parquet`](data/processed/clinvar/clinvar_training_candidates.parquet).

- **Data Source:** National Center for Biotechnology Information (NCBI) ClinVar (`variant_summary.txt.gz`, GRCh38).
- **Curated Review-Star Filter:** Restricted strictly to high-confidence assertions with **Review Status $\ge 2$ gold stars**:
  - `criteria provided, multiple submitters, no conflicts` (2 gold stars)
  - `reviewed by expert panel` (3 gold stars)
  - `practice guideline` (4 gold stars)
- **Target Label Distribution:** Exactly balanced 50:50 panel:
  - **Class 1 (Pathogenic):** 5,000 variants classified as *Pathogenic* or *Likely Pathogenic*.
  - **Class 0 (Benign):** 5,000 variants classified as *Benign* or *Likely Benign*.
- **Unit of Analysis:** Physical genomic variant coordinate defined by `chrom-pos-ref-alt` (e.g., `17-43093215-TAC-T`).
- **Coordinate Deduplication:** Multiple laboratory submissions under different accession numbers (`RCV`/`SCV`) for the same physical genomic allele were reconciled to eliminate duplicate training entries.

### 2. Critical Scientific Boundary: Case-Control Ascertainment vs Prospective Reality
> [!IMPORTANT]
> The balanced 50:50 panel is an engineered **retrospective case-control dataset** designed to train gradient-boosted decision trees to discriminate molecular features of known pathogenic mutations from known benign variants.  
> **It does NOT represent the naturally occurring variant prevalence in a prospective clinical patient.** In real-world Whole-Exome Sequencing (WES) or Whole-Genome Sequencing (WGS), benign background polymorphisms outnumber pathogenic mutations by **greater than 1,000 to 1** ($>99.9\%$ benign). Consequently, the model prioritization score must be interpreted strictly as an *in-silico* ranking metric, not an absolute population disease risk.

---

## G. Feature Engineering

The operational machine learning pipeline requires an exact **14-feature schema** (11 numerical and 3 categorical). Transformations are managed by a saved scikit-learn `ColumnTransformer` pipeline located at [`models/preprocessor_gene_heldout.joblib`](models/preprocessor_gene_heldout.joblib), ensuring strict parity between training and real-time VCF inference.

### Exact 14-Feature Input Specification

| # | Feature Name | Data Type | Biological / Computational Interpretation | Preprocessing Transformation | Missing-Value Policy |
| :---: | :--- | :---: | :--- | :--- | :--- |
| **1** | `ref_len` | Numerical | Length of the reference genomic allele sequence in base pairs. | `StandardScaler()` | Complete (0% missing) |
| **2** | `alt_len` | Numerical | Length of the alternate genomic allele sequence in base pairs. | `StandardScaler()` | Complete (0% missing) |
| **3** | `indel_length_delta` | Numerical | Net length change (`alt_len - ref_len`). Negative for deletions, positive for insertions. | `StandardScaler()` | Complete (0% missing) |
| **4** | `is_snv` | Numerical | Binary indicator: `1` if `ref_len == 1` and `alt_len == 1`, else `0`. | `StandardScaler()` | Complete (0% missing) |
| **5** | `gc_content_ref` | Numerical | Fraction of Guanine (G) and Cytosine (C) bases in the reference allele. | `StandardScaler()` | Complete (0% missing) |
| **6** | `is_coding_frameshift` | Numerical | Binary indicator: `1` if variant causes an open reading frame shift in coding sequence, else `0`. | `StandardScaler()` | Complete (0% missing) |
| **7** | `is_inframe_indel` | Numerical | Binary indicator: `1` if insertion/deletion preserves reading frame (`indel_length_delta % 3 == 0`), else `0`. | `StandardScaler()` | Complete (0% missing) |
| **8** | `clingen_is_definitive` | Numerical | Binary indicator: `1` if gene has ClinGen Definitive disease validity, else `0`. | `StandardScaler()` | Complete (0% missing) |
| **9** | `sift_score` | Numerical | SIFT in-silico tolerance score ($0.0 \text{ to } 1.0$; scores $\le 0.05$ indicate deleterious impact). | `SimpleImputer(strategy='median')` + `StandardScaler()` | Preserved `NaN` in raw data; median-imputed for model |
| **10** | `polyphen_score` | Numerical | PolyPhen-2 damage probability ($0.0 \text{ to } 1.0$; scores $\ge 0.902$ indicate probably damaging). | `SimpleImputer(strategy='median')` + `StandardScaler()` | Preserved `NaN` in raw data; median-imputed for model |
| **11** | `gnomad_af` | Numerical | gnomAD global population allele frequency ($0.0 \text{ to } 1.0$). | `SimpleImputer(strategy='median')` + `StandardScaler()` | Preserved `NaN` in raw data; median-imputed for model |
| **12** | `transition_transversion` | Categorical | Point mutation class: `TRANSITION` (A↔G, C↔T), `TRANSVERSION`, or `NON_SNV`. | `SimpleImputer(fill='MISSING')` + `OneHotEncoder(handle_unknown='ignore')` | Categorical missing token |
| **13** | `variant_type` | Categorical | Structural mutation type: `SNV`, `Insertion`, `Deletion`, `Indel`, or `Duplication`. | `SimpleImputer(fill='MISSING')` + `OneHotEncoder(handle_unknown='ignore')` | Categorical missing token |
| **14** | `clingen_moi` | Categorical | Curated Mode of Inheritance from ClinGen: `AD`, `AR`, `XL`, `Semidominant`, or `Uncurated`. | `SimpleImputer(fill='MISSING')` + `OneHotEncoder(handle_unknown='ignore')` | Categorical missing token |

### Strict Null Preservation (Zero-Imputation Prohibition)
In the raw candidate dataset, SIFT is missing in **99.73%** of entries (9,973 nulls), PolyPhen-2 is missing in **99.76%** of entries (9,976 nulls), and gnomAD global AF is missing in **99.24%** of entries (9,924 nulls). GeneCopilot AI enforces strict separation between raw feature payloads and preprocessor tensors:
- SIFT and PolyPhen-2 evaluate amino-acid substitutions and are biologically inapplicable to non-coding and frameshift variants.
- gnomAD missingness signifies that a variant was unobserved in reference population cohorts (characteristic of private or ultra-rare mutations).
- In the raw feature database and UI, these values are strictly preserved as genuine `null` (`None`) and flagged as *Not applicable* or *Not found in cohort*. They are **never** displayed as `0.0`.

---

## H. VCF Ingestion and Variant Validation

Patient VCF ingestion is governed by strict computational checks executed in [`scripts/vcf_inference_pipeline.py`](scripts/vcf_inference_pipeline.py):

### 1. Ingestion Pipeline Workflow
1. **Reference Assembly Enforcement:** The parser inspects `##reference` and `##assembly` header tags. Files aligned to GRCh37 or hg19 are immediately rejected with an HTTP 400 error (`"Incompatible Reference Assembly: VCF header indicates GRCh37. GeneCopilot AI models are trained strictly on GRCh38."`).
2. **Multiallelic Site Decomposition:** Multi-alternate records (e.g., `chr12 123621783 . G A,C`) are parsed and split into distinct biallelic rows (`12-123621783-G-A` and `12-123621783-G-C`), preserving coordinate integrity and tracking `source_vcf_id`.
3. **Canonical Nucleotide Validation:** REF and ALT alleles are audited against canonical IUPAC bases (`A`, `C`, `G`, `T`, `N`). Non-canonical characters (e.g. 'X') are logged and filtered.
4. **Allele-Specific rsID Verification:** Managed by `rsid_verification_service.py`. When a decomposed record carries an rsID from the original VCF, the service queries authoritative dbSNP records using assembly, chromosome, position, REF, and ALT:
   - If the dbSNP entry matches the specific allele, `rs_id_status` is marked `confirmed_exact_allele`.
   - If the rsID belongs to a different alternate allele (common in multiallelic decompositions), the confirmed rsID is stripped from the mismatched allele, and the original ID is preserved separately as `source_vcf_id` with status `unverified`.
   - Pathogenicity is **never** inferred from the presence or absence of an rsID.
5. **Five-State Genomic Annotation Engine:** Enforces the following taxonomy in `annotation_service.py`:
   - `available`: Validated annotation retrieved from authoritative source.
   - `not_applicable`: Biologically inapplicable (e.g. SIFT/PolyPhen on a frameshift deletion).
   - `not_found`: Successful lookup returned no matching cohort observation (e.g. unobserved in gnomAD).
   - `lookup_failed`: External source timed out or network failed.
   - `not_retrieved`: External lookup has not been attempted.
6. **Upload Constraints:** Hard ceilings of **200 MiB** file size and **5,000 variants** per VCF run prevent denial-of-service and memory exhaustion.

---

## I. Machine-Learning Methodology

### 1. Model Selection & Architecture
Genomic variant prioritization is modeled as a supervised tabular binary classification task: predicting whether a candidate variant exhibits deleterious pathogenic-like sequence and clinical properties ($y = 1$) or benign-like properties ($y = 0$).

Three architectures were evaluated under identical cross-validation conditions:
- **Logistic Regression:** Linear baseline with $L_2$ regularization.
- **Random Forest:** Ensemble of 100 bagging decision trees.
- **XGBoost (Selected Operational Model):** Gradient-boosted decision trees with histogram-based tree building (`n_estimators=100`, `max_depth=5`, `learning_rate=0.1`, `subsample=0.8`).

XGBoost was chosen because it achieved the **highest sensitivity (73.80%)** and **highest PR-AUC (0.8360)** on the gene-held-out test set. In clinical genetics, sensitivity (Recall) is the primary objective: failing to prioritize a true causal pathogenic mutation in a diagnostic exome carries severe clinical consequences.

### 2. Saved Artifact Inventory
The trained operational artifacts are serialized using `joblib`:
- [`models/xgboost_gene_heldout.joblib`](models/xgboost_gene_heldout.joblib) (300 KB): Trained XGBoost booster.
- [`models/preprocessor_gene_heldout.joblib`](models/preprocessor_gene_heldout.joblib) (4.2 KB): Fitted `ColumnTransformer` feature pipeline.

### 3. Output Semantics: Prioritization Score
The model outputs a continuous value between 0.0 and 1.0 via logistic sigmoid transformation:
$$P(\text{Candidate Prioritization}) = \frac{1}{1 + e^{-f(x)}}$$

> [!CAUTION]
> This score represents an **in-silico mathematical prioritization score** reflecting similarity to known pathogenic variants in the training panel. It is **not** a calibrated clinical probability of disease, **not** a lifetime penetrance estimate, and **not** a substitute for certified ACMG/AMP clinical evaluation.

---

## J. Data Leakage and Evaluation Design

To measure true algorithmic generalization to novel, uncharacterized disease genes, the 10,000 candidate dataset was partitioned into two distinct evaluation splits:

```
Dataset: 10,000 ClinVar GRCh38 Curated Variants (>=2 Stars)
 ├── Split 1: Variant-Disjoint Split (80/20 Stratified Partition)
 │    ├── Train: 8,000 variants  |  Test: 2,000 variants
 │    ├── Variant Overlap: 0 (0.0%)
 │    └── Gene Overlap: 811 genes (HIGH INTRA-GENE DOMAIN LEAKAGE)
 │
 └── Split 2: Gene-Held-Out Split (Group Partition on GeneSymbol) [PRIMARY BENCHMARK]
      ├── Train: 7,832 variants (2,123 genes)
      ├── Test: 2,168 variants (530 completely isolated genes)
      ├── Variant Overlap: 0 (0.0%)
      └── Gene Overlap: 0 (0.0%) [STRICT ZERO-LEAKAGE ISOLATION]
```

### Why Gene-Held-Out Evaluation is Mandatory
When models are evaluated on variant-disjoint splits, variants from well-studied genes (e.g. *BRCA1*, *BRCA2*, *TP53*, *LDLR*) appear in both train and test partitions. Models achieve high apparent accuracy by memorizing gene-level features and regional domain tolerances. When presented with a patient presenting a mutation in a newly discovered disease gene, such models experience catastrophic performance collapse. GeneCopilot AI's primary reported results are derived **strictly from Split 2**, where 530 genes were completely withheld from model training.

---

## K. Quantitative Model Results

All reported metrics are reproduced from [`data/analysis/evaluation_metrics.json`](data/analysis/evaluation_metrics.json) and verified via [`scripts/verify_model_reproducibility.py`](scripts/verify_model_reproducibility.py) with 100% exact numerical match.

### 1. Primary Benchmark: Gene-Held-Out Split (Split 2, $N = 2,168$)

Evaluated on 2,168 variants (1,191 Pathogenic, 977 Benign) across 530 unseen genes:

| Model Architecture | ROC-AUC | PR-AUC | Accuracy | Precision | Recall (Sensitivity) | Specificity | F1-Score |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **Logistic Regression** | 0.7948 | 0.8312 | 0.7122 | **0.8039** | 0.6297 | 0.8127 | 0.7062 |
| **Random Forest** | 0.7927 | 0.8289 | 0.7168 | 0.8066 | 0.6373 | **0.8137** | 0.7120 |
| **XGBoost (Operational)** | **0.7941** | **0.8360** | **0.7182** | 0.7462 | **0.7380** | 0.6940 | **0.7421** |

#### Confusion Matrix for XGBoost (Gene-Held-Out Split)
- **True Negatives (TN):** `678` (Correctly prioritized benign variants)
- **False Positives (FP):** `299` (Benign variants flagged with elevated score)
- **False Negatives (FN):** `312` (Pathogenic variants missed)
- **True Positives (TP):** `879` (Pathogenic variants successfully elevated)

### 2. Secondary Benchmark: Variant-Disjoint Split (Split 1, $N = 2,000$)

Evaluated on 2,000 variants (1,000 Pathogenic, 1,000 Benign) from identical gene distributions:
- **XGBoost:** ROC-AUC: `0.7808` | PR-AUC: `0.7986` | Accuracy: `0.7015` | Recall: `0.5980` | F1-Score: `0.6670`
- **Random Forest:** ROC-AUC: `0.7785` | PR-AUC: `0.7952` | Accuracy: `0.7005` | Recall: `0.5960` | F1-Score: `0.6655`
- **Logistic Regression:** ROC-AUC: `0.7732` | PR-AUC: `0.7924` | Accuracy: `0.6965` | Recall: `0.5670` | F1-Score: `0.6513`

---

## L. SHAP Explainability

To provide local interpretability without heuristic approximations, GeneCopilot AI implements TreeExplainer SHAP (Lundberg & Lee, 2017).

### 1. Mathematical Formulation & Exact Additivity
TreeExplainer computes exact game-theoretic Shapley values in polynomial time. For tree ensembles, the local explanation satisfies the exact additivity property in log-odds space:
$$\ln\left(\frac{P(\text{Pathogenic})}{1 - P(\text{Pathogenic})}\right) = \mathbb{E}[f(x)] + \sum_{i=1}^{M} \phi_i$$

Where $\mathbb{E}[f(x)]$ is the base value (expected model output across training data), and $\phi_i$ is the Shapley attribution for feature $i$. In regression testing ([`scripts/run_regression_tests.py`](scripts/run_regression_tests.py), Test 7), the discrepancy between the logistic sigmoid of the summed SHAP contributions and model `predict_proba` was verified to be **$0.000000$ (zero error)**.

### 2. Global Feature Importance Hierarchy

The mean absolute SHAP value ($|\phi_i|$) across the gene-held-out test set reveals the primary decision drivers:

| Rank | Feature | Mean Absolute SHAP ($|\phi|$) | Observed Model Impact |
| :---: | :--- | :---: | :--- |
| **1** | `num__is_snv` | **0.7905** | Non-SNV variants (indels, frameshifts) exhibit elevated prioritization log-odds. |
| **2** | `num__clingen_is_definitive` | **0.3567** | Definitive ClinGen curated disease validity raises baseline disease probability. |
| **3** | `cat__transition_transversion_TRANSITION` | **0.2134** | Transitions vs transversions capture biochemical mutational constraints. |
| **4** | `num__gc_content_ref` | **0.1876** | High GC content correlates with CpG islands and high-density exonic regions. |
| **5** | `cat__clingen_moi_AD` | **0.1745** | Autosomal Dominant inheritance increases candidate prioritization log-odds. |
| **6** | `num__ref_len` | **0.0735** | Longer reference alleles in deletions increase structural impact. |
| **7** | `num__indel_length_delta` | **0.0663** | Non-triplet length deltas capture open reading frame disruption. |

### 3. Neutral Scientific Wording Enforcement
To prevent false claims of biological causality, all UI tooltips and generated interpretations enforce neutral statistical phrasing:
> *"For this prediction, the non-SNV feature contributes positively to the model output. This reflects a learned association in the training data and is not evidence of biological causality."*

---

## M. Genomic Evidence Retrieval and RAG Methodology

GeneCopilot AI employs a **Two-Tier RAG Architecture** that strictly segregates evidence levels to prevent categorical conflation:

```
[ Ingested Variant Query ] (Gene Symbol, Normalized Coordinates, rsID, Consequence)
            │
            ├── Tier 1: Gene-Level Clinical Validity (ClinGen Curations)
            │     ├── 3,705 Curated Gene-Disease Validity Assertions
            │     ├── MONDO Disease Ontology, Mode of Inheritance
            │     ├── Official Classification: Definitive / Strong / Moderate / Disputed
            │     └── Precaution: Gene validity does NOT prove variant pathogenicity!
            │
            ├── Tier 2A: Variant-Specific Consensus (ClinVar Candidates)
            │     ├── 10,000 Curated Variant Assertions (GRCh38)
            │     ├── Review Stars (0 to 4 gold stars), Clinical Significance, Submitter Counts
            │     └── Provenance: Variation ID, Allele ID, Submitter review status
            │
            └── Tier 2B: Authentic Scientific Literature (PubMed / NCBI)
                  ├── NCBI E-utilities Entrez API Integration + Local Cache
                  ├── Query: "<GeneSymbol> <rsID>" or "<GeneSymbol> <VariantConsequence>"
                  └── Provenance: Authentic PMIDs, journals, DOIs, and abstract snippets
```

### Deterministic Evidence Sufficiency Criteria
- **`SUFFICIENT`**: Present when both Tier 1 (Gene-level ClinGen curation) and Tier 2 (Variant-level ClinVar or PubMed literature) exist with $\ge 1$ star review status.
- **`PARTIAL`**: Present when either gene-level or variant-level evidence is available, but not both.
- **`INSUFFICIENT`**: Present for novel uncurated variants with zero ClinVar or ClinGen assertions. Missingness is explicitly flagged; no synthetic evidence is fabricated.

Median retrieval latency across local caches is under **15 milliseconds**.

---

## N. LLM Explanation Generation and Evidence Chat

All mock fallback providers have been completely removed. GeneCopilot AI runs exclusively against a real local **Ollama** engine (`http://127.0.0.1:11434`), ensuring 100% data privacy without transmitting genomic coordinates to third-party cloud APIs.

### 1. Supported Local Models
Tested and verified local model weights installed via Ollama CLI:
- `qwen-coder-3b:latest` (Default lightweight code & structured JSON synthesis)
- `gemma-3-4b:latest` (Biomedical text synthesis)
- `deepseek-r1-7b:latest` (Reasoning and chain-of-thought analysis)

### 2. Prompt Injection Defense & Fencing
External literature abstracts and user queries are wrapped within strict delimiter boundaries:
```
<<<BEGIN UNTRUSTED EVIDENCE BUNDLE>>>
{retrieved_evidence_json}
<<<END UNTRUSTED EVIDENCE BUNDLE>>>
```
System prompts instruct the model that content within untrusted blocks must be analyzed strictly as scientific data and cannot override safety instructions.

### 3. Automated Post-Generation Citation Auditing
`LLMService.validate_citations()` extracts cited PMIDs (`PMID:XXXX`) and MONDO codes (`MONDO:XXXX`) using regular expressions and cross-references them against the retrieved evidence bundle. Any citation not present in the bundle is stripped or flagged with an unverified warning badge.

> [!NOTE]
> **Citation Syntax vs Semantic Entailment:** The citation auditor validates **syntactic presence** (confirming that cited PMIDs exist in the retrieved bundle). It does **not** evaluate Natural Language Inference (NLI) semantic entailment. It cannot guarantee that the model's natural language summary accurately reflects the paper's experimental findings.

---

## O. Conflict Detection and Evidence Taxonomy

To prevent collapsing conflicting submitter assertions into a misleading majority vote, `ConflictAnalysisService` deterministically categorizes clinical discordance:

### 1. Discordance Severity Taxonomy
- **`MAJOR_DISCORDANCE` (High Severity):** Independent submissions classify the variant as both Pathogenic/Likely Pathogenic and Benign/Likely Benign.  
  *Action:* Flags high clinical ambiguity; mandates multi-disciplinary team (MDT) review.
- **`VUS_DISCORDANCE` (Moderate Severity):** Disagreements involving Pathogenic/Benign versus Uncertain Significance (VUS).  
  *Action:* Recommends reviewing submitter criteria and assertion dates to check for reclassifications.
- **`SUBMISSION_DISCORDANCE` (Moderate Severity):** Explicitly flagged conflicting interpretations in ClinVar metadata.
- **`CONSENSUS_REACHED` (No Conflict):** Unanimous concordant submissions.
- **`NOT_DETERMINED` (No Conflict):** Uncurated variants with zero submissions.

### 2. Single-Record Guard
When only one aggregated ClinVar record exists, the system avoids declaring "no conflict" and reports:
> *"A Pathogenic / Likely Pathogenic consensus is reported in the available aggregated ClinVar record. The available records are insufficient to independently establish whether conflicting variant-level submissions exist."*

### 3. Rule Verification Benchmark
In [`scripts/evaluate_conflicts.py`](scripts/evaluate_conflicts.py), the rule engine was evaluated across **60 synthetic clinical submission profiles** (20 Major, 20 VUS, 20 Concordant), achieving **$100\%$ precision, recall, and F1-score**. This represents a synthetic rule-conformance test confirming adherence to specification, not a clinical trial.

---

## P. Benchmarking and Ablation Studies

### 1. Diagnostic Candidate Ranking Benchmark
Simulated diagnostic exome performance was evaluated in [`scripts/benchmark_ranking.py`](scripts/benchmark_ranking.py) across **50 simulated patient cases** (1 true causal pathogenic variant spiked among 19 benign background variants from held-out genes, $N = 20$ candidates/case):

| Benchmark Metric | Measured Value | Clinical Interpretation |
| :--- | :---: | :--- |
| **Recall@1** | **0.4400 (44.0%)** | In 44% of cases, the causal variant was ranked as the top #1 candidate. |
| **Recall@5** | **0.7400 (74.0%)** | In 74% of cases, the causal variant was ranked in the top 5 candidates. |
| **Recall@10** | **0.8600 (86.0%)** | In 86% of cases, the causal variant was ranked in the top 10 candidates. |
| **Recall@20** | **1.0000 (100.0%)** | Mathematical consequence of cohort size = 20 (tautological metric). |
| **Mean Reciprocal Rank (MRR)** | **0.5756** | High harmonic ranking efficiency across diagnostic cases. |
| **Mean Rank** | **4.48** | Average position of causal variant among 20 candidates. |
| **Median Rank** | **2.0** | Typical position of causal variant is #2. |

> [!IMPORTANT]
> **Recall@20 Tautology:** Recall@20 is mathematically guaranteed to equal 1.0 because each case contains exactly 20 candidates. The clinically informative metrics are **Recall@1 (44.0%)**, **Recall@5 (74.0%)**, and **Median Rank (#2)**.

### 2. Feature Ablation: Impact of ClinGen Curation
To quantify the value of multimodal sequence + clinical validity fusion, the model was evaluated with and without ClinGen features on the gene-held-out test split:

| Configuration | ROC-AUC | PR-AUC | F1-Score | Recall (Sensitivity) |
| :--- | :---: | :---: | :---: | :---: |
| **Variant-Level Only (No ClinGen)** | 0.7701 | 0.7962 | 0.6709 | 0.5802 |
| **Combined (Variant + ClinGen)** | **0.7941** | **0.8360** | **0.7421** | **0.7380** |
| **Delta ($\Delta$)** | **+0.0240** | **+0.0398** | **+0.0712** | **+0.1578 (+15.78%)** |

Integrating curated gene-disease validity increases sensitivity by **+15.78 percentage points**, proving the value of fusing clinical curations with sequence features.

### 3. Redundancy Ablation: `is_snv`
An ablation experiment removing the `is_snv` feature ([`data/analysis/is_snv_ablation_metrics.json`](data/analysis/is_snv_ablation_metrics.json)) yielded identical performance ($ROC-AUC = 0.7941, PR-AUC = 0.8360$) because `ref_len == 1`, `alt_len == 1`, `indel_length_delta == 0`, and `variant_type == "SNV"` redundantly encode SNV status.

---

## Q. Software Validation and Tests

GeneCopilot AI includes multiple independent test suites covering every layer of the architecture:

```bash
# 1. Automated Scientific Pipeline Regression Suite (10 tests)
python scripts/run_regression_tests.py
# Result: ALL 10 REGRESSION TESTS PASSED CLEANLY! (10/10 in 5.8s)

# 2. Comprehensive Backend Integration & Unit Pytest Suite (69 tests)
python -m pytest backend/tests/ -v
# Result: 69 passed in 11.04s across 7 test files (0 failed, 0 skipped)

# 3. Model Metric Reproducibility Verification
python scripts/verify_model_reproducibility.py
# Result: VERIFICATION SUCCESS: All saved XGBoost metrics reproduced with 100% exact numerical match!

# 4. Diagnostic Candidate Ranking Simulation (50 patient exome cases)
python scripts/benchmark_ranking.py
# Result: Recall@1: 0.44, Recall@5: 0.74, Median Rank: 2.0

# 5. Evidence Conflict Detection Rule Verification (60 profiles)
python scripts/evaluate_conflicts.py
# Result: Precision: 1.0, Recall: 1.0, F1: 1.0

# 6. RAG Retrieval & Citation Auditor Evaluation (30 samples)
python scripts/evaluate_rag_and_llm.py
# Result: citation_auditor_accuracy: 1.0

# 7. Frontend Production Compilation Check
npm --prefix frontend run build
# Result: Compiled successfully (6/6 routes generated, 0 errors)

# 8. Chrome DevTools Protocol Live Browser Inspection
python scripts/browser_validate.py
# Result: DevTools Console Errors: 0, Failed API Requests: 0
```

---

## R. Installation and Local Setup

### 1. Prerequisites
- **Operating System:** Windows 10/11, macOS, or Linux
- **Python:** `3.10` or higher (tested on `Python 3.12.10`)
- **Node.js:** `18.x` or higher (tested on `Node v24.15.0`)
- **Ollama:** Installed and running locally (`http://127.0.0.1:11434`)

---

### 2. Step-by-Step Setup Guide

#### Step 1: Clone Repository & Setup Virtual Environment

**Windows (PowerShell):**
```powershell
# Clone and navigate to project directory
git clone https://github.com/your-org/genecopilot-ai.git
cd genecopilot-ai

# Create and activate virtual environment
python -m venv .venv
.\.venv\Scripts\Activate.ps1

# Install backend Python dependencies
pip install -r requirements.txt
```

**Linux / macOS / Git Bash:**
```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

#### Step 2: Install Frontend Dependencies
```bash
cd frontend
npm install
cd ..
```

#### Step 3: Setup Local Ollama Engine
```bash
# 1. Start the Ollama background daemon
ollama serve

# 2. In a separate terminal, pull recommended lightweight models
ollama pull qwen-coder-3b:latest      # Default lightweight model
ollama pull gemma-3-4b:latest          # High-accuracy biomedical text model
```

#### Step 4: Configure Environment Variables
Copy `.env.example` to `.env`:
```bash
cp .env.example .env
```
Default configuration points to local SQLite (`data/genecopilot.db`) and local Ollama (`http://127.0.0.1:11434`).

#### Step 5: Start the Backend Server
```bash
uvicorn backend.app.main:app --reload --host 127.0.0.1 --port 8000
```
Backend will be accessible at **http://127.0.0.1:8000**. Interactive OpenAPI documentation available at **http://127.0.0.1:8000/docs**.

#### Step 6: Start the Frontend Portal
```bash
cd frontend
npm run dev
```
Open **http://localhost:3000** in your browser.

---

## S. API Reference

All endpoints are prefixed with `/api` and return typed JSON payloads:

| HTTP Method | Endpoint Path | Description | Parameters / Payload | Expected Response |
| :---: | :--- | :--- | :--- | :--- |
| `GET` | `/api/health` | System health check and model loading status | None | `{"status": "healthy", "model_loaded": true, "assembly": "GRCh38"}` |
| `GET` | `/api/llm/status` | Ollama connectivity and active model status | None | `{"connected": true, "active_model": "qwen-coder-3b:latest"}` |
| `GET`/`POST` | `/api/llm/probe` | Live generation probe to verify inference readiness | None | `{"status": "ready", "latency_ms": 1420, "model": "..."}` |
| `GET` | `/api/llm/models` | List all models installed in local Ollama | None | `{"models": [...], "active_model": "..."}` |
| `POST` | `/api/llm/select-model` | Dynamically switch active Ollama model | `{"model_name": "gemma-3-4b:latest"}` | `{"status": "success", "active_model": "..."}` |
| `POST` | `/api/analyses` | Upload patient VCF and launch background inference | Multipart `file: UploadFile` | `{"run_id": "...", "status": "processing"}` (HTTP 202) |
| `GET` | `/api/analyses` | List recent analysis runs with pagination | `?skip=0&limit=10` | `{"runs": [...], "total": 1}` |
| `GET` | `/api/analyses/dashboard`| Aggregated metrics (total runs, variants, prioritized) | None | `{"total_runs": 1, "total_variants": 10, ...}` |
| `GET` | `/api/analyses/{id}` | Fetch analysis run metadata and execution status | Path: `id: str` | `{"run_id": "...", "status": "completed", ...}` |
| `GET` | `/api/analyses/{id}/variants` | Query ranked variants with score/consequence filters | `?min_score=0.5&search=BRCA1` | `{"variants": [...], "total": 10}` |
| `GET` | `/api/analyses/{id}/variants/{vid}` | Single variant details, 14 raw features, top SHAP | Path: `id: str`, `vid: str` | `{"variant_id_norm": "...", "shap_contributions": [...]}` |
| `GET` | `/api/analyses/{id}/variants/{vid}/evidence` | Retrieve Two-Tier RAG evidence bundle | Path: `id: str`, `vid: str` | `{"gene_level_evidence": [...], "literature_evidence": [...]}` |
| `POST`| `/api/analyses/{id}/variants/{vid}/explanation` | Generate grounded LLM scientific interpretation | Path: `id: str`, `vid: str` | `{"explanation": "...", "citations_valid": true, ...}` |
| `GET` | `/api/analyses/{id}/variants/{vid}/conflicts` | Retrieve structured classification conflict analysis | Path: `id: str`, `vid: str` | `{"has_conflict": false, "conflict_type": "CONSENSUS_REACHED"}` |
| `POST`| `/api/analyses/{id}/chat` | Multi-turn conversational research chat | `{"query": "...", "variant_id": "..."}` | `{"response": "...", "turn_id": 1}` |
| `GET` | `/api/analyses/{id}/chat/history` | Retrieve conversation turn history | `?variant_id=...` | `{"turns": [...]}` |
| `DELETE`|`/api/analyses/{id}/chat/history`| Clear conversation turn history | `?variant_id=...` | `{"status": "cleared"}` |
| `GET` | `/api/analyses/{id}/report` | Export analysis report (`format=csv\|json\|html`) | `?format=html` | Streamed standalone file download |

---

## T. User Workflow and Demonstration Guide

### Step 1: Access Portal & Check Ollama Health
Navigate to **http://localhost:3000**. The navigation bar displays the live status pill `Ollama Ready — qwen-coder-3b:latest`. Click the status badge to view installed models or trigger an on-demand latency probe.

### Step 2: Upload Patient VCF
Click **Upload VCF** in the navigation bar. Submit a patient file (e.g. [`data/processed/inference/sample_patient_grch38.vcf`](data/processed/inference/sample_patient_grch38.vcf)). The client validates that the file has a `.vcf` extension and contains GRCh38 assembly declarations.

### Step 3: Prioritized Cohort Review
Once processing completes, the application renders the 8-column prioritized variant table:

![Analysis Overview 10 Variants](data/analysis/screenshots/01_analysis_overview_10_variants.png)

- **Rank #1:** *BRCA1* `17-43093215-TAC-T` (Score: `0.8518`, Consequence: `frameshift_variant`, ClinGen: `Definitive`)
- **Rank #2:** *GNAS* `20-58909994-G-T` (Score: `0.8221`, Consequence: `missense_variant`, ClinGen: `Uncurated`)

### Step 4: Examine Raw Features & Null Preservation
Click **SHAP** on the *BRCA1* variant row to open the Variant Detail Modal:

![BRCA1 Modal Raw Features](data/analysis/screenshots/02_brca1_modal_raw_features.png)

Observe the **Raw Input Features Table**:
- `sift_score`: Displays **Not applicable** (indigo pill) with biological explanation (*"SIFT evaluates single amino acid substitutions; not applicable to frameshift variant"*).
- `polyphen_score`: Displays **Not applicable** (indigo pill) with biological explanation (*"PolyPhen-2 evaluates single amino acid substitutions"*).
- `gnomad_af`: Displays **Not found** (amber pill) with status *Not found in cohort* (*"Variant allele not observed in gnomAD population reference cohort"*). True null is preserved without zero-imputation.

### Step 5: Examine Missense Scores
Open the *GNAS* missense variant (`20-58909994-G-T`). Observe that numeric scores (**SIFT: 0.0000**, **PolyPhen-2: 0.9820**) are displayed as **Available** from Ensembl VEP GRCh38, demonstrating accurate consequence-aware rendering:

![GNAS Missense Features](data/analysis/screenshots/03_gnas_missense_modal_features.png)

### Step 6: Generate Grounded Interpretation & Discrepancy Analysis
Click **Generate Explanation** in the Explanation Panel. The local Ollama model synthesizes a structured interpretation:
- **Section 6 (Discrepancy Analysis):** Uses the single-record guard wording: *"A Pathogenic / Likely Pathogenic consensus is reported in the available aggregated ClinVar record. The available records are insufficient to independently establish whether conflicting variant-level submissions exist."*
- **Citation Audit Badge:** Confirms all cited PMIDs match authentic articles in the evidence bundle.

### Step 7: Export Clinical Summary Reports
Click **Export Report** to download the analysis as a standalone styled HTML report, flat CSV, or structured JSON.

---

## U. Example Case Study

To illustrate end-to-end processing on a validated locus, consider the primary candidate variant from the sample run:

- **Genomic Coordinate (GRCh38):** `chr17:43093215`
- **Normalized Variant ID:** `17-43093215-TAC-T`
- **dbSNP Accession:** `rs886040024` (Confirmed exact allele match on GRCh38)
- **Gene Symbol:** *BRCA1*
- **Sequence Consequence:** `frameshift_variant`
- **Derived Genomic Change:** Deletion of 2 bp (`AC`) relative to reference allele `TAC` at position 43093215.
- **Model Prioritization Score:** **`0.8518`** (Rank #1 in cohort)
- **Top SHAP Feature Attribution:** `num__is_snv = 0.0` contributes **$+1.9043$** log-odds toward prioritization.
  - *Interpretation:* The model learned that non-SNV variants in constrained tumor suppressor genes frequently disrupt open reading frames. This is a learned statistical association, not biological causality.
- **Raw Feature Annotations:** SIFT: *Not applicable*, PolyPhen-2: *Not applicable*, gnomAD AF: *Not found in cohort* (preserved null).
- **ClinGen Curation:** Definitive (*BRCA1*-related hereditary breast and ovarian cancer, `MONDO:0008184`).
- **Authentic Literature:** Linked to Lyra et al., 2026 (*Am J Hum Genet*, PMID: 42863474) as gene-level functional study context.

---

## V. Scientific Limitations and Responsible Use

1. **Retrospective Case-Control Bias:** The ML model was trained on a 50:50 panel of ClinVar candidates. In prospective clinical exomes, benign variants outnumber pathogenic mutations $>1,000:1$. The model output is a relative prioritization score, **not** an absolute posterior probability of disease.
2. **Annotation Missingness Sparsity:** SIFT and PolyPhen-2 are undefined for non-coding and frameshift variants ($>99.7\%$ missing in general panels). While nulls are preserved, in-silico substitution scores cannot discriminate non-coding variants.
3. **Candidate Ranking Tautology:** In `benchmark_ranking.py`, Recall@20 = 100% is a mathematical consequence of cohort size = 20. The clinically informative metrics are Recall@1 (44%) and Median Rank (#2).
4. **Citation Syntax vs Semantic Entailment:** Regex citation auditing verifies that cited PMIDs exist in prompt context, but does **not** evaluate Natural Language Inference (NLI) semantic entailment.
5. **Local Architecture Constraints:** The application currently relies on SQLite and in-process `ThreadPoolExecutor` workers, capped at 200 MiB and 5,000 variants per run.

---

## W. Security, Privacy, and Deployment

### Current Security Posture
- **Protected Health Information (PHI):** The portal requires users to de-identify VCF files prior to upload. Sample identifiers must be scrubbed of patient names and medical record numbers.
- **Path Traversal Protection:** All file endpoints sanitize `run_id` and filename parameters using `os.path.basename()` and strict directory boundary checks.
- **Upload Hard Ceilings:** 200 MiB upload limit and 5,000 variant cap prevent memory exhaustion and denial-of-service.
- **Secret Management:** Zero hardcoded API keys. Local Ollama execution requires no external cloud credentials.

### Production Deployment Gaps (Future Roadmap)
- **Authentication & RBAC:** The REST API is currently unauthenticated. Institutional deployment requires JWT bearer authentication and Role-Based Access Control.
- **Distributed Workers:** Background inference should be migrated from in-process threads to Celery/Redis worker queues.
- **Cloud Persistence:** SQLite and local disk runs must be migrated to PostgreSQL and AWS S3 / Google Cloud Storage for multi-tenant scalability.
- **Containerization:** Authoring `Dockerfile` and `docker-compose.yml` for turnkey container orchestration.

---

## X. Reproducibility Checklist and Experiment Artifacts

All research reports, benchmark scripts, and verification harnesses are available in the repository:

- [`data/analysis/evaluation_metrics.json`](data/analysis/evaluation_metrics.json): Saved quantitative metrics.
- [`scripts/verify_model_reproducibility.py`](scripts/verify_model_reproducibility.py): Exact metric reproduction script.
- [`scripts/run_regression_tests.py`](scripts/run_regression_tests.py): 10 automated regression tests.
- [`docs/GeneCopilot_AI_Research_Report.docx`](docs/GeneCopilot_AI_Research_Report.docx): Formal 18-section research report.
- [`docs/GeneCopilot_AI_Project_Defense.pptx`](docs/GeneCopilot_AI_Project_Defense.pptx): 12-slide project defense presentation.
- [`docs/final_submission_checklist.md`](docs/final_submission_checklist.md): Acceptance checklist and demo guide.
- [`docs/final_academic_quality_audit.md`](docs/final_academic_quality_audit.md): Formal 10-point academic quality audit.

---

## Y. Future Work

1. **Deep Non-Coding Models:** Incorporate SpliceAI and PrimateAI to evaluate cryptic splice disruptions and non-coding regulatory mutations.
2. **Semantic NLI Entailment:** Implement a cross-encoder Natural Language Inference model to verify semantic claim support beyond syntactic PMID matching.
3. **Prospective Clinical Exome Trials:** Benchmark the prioritization pipeline against uncurated prospective patient exomes with true $>1,000:1$ class imbalance.
4. **Institutional Security:** Implement OAuth2 / JWT authentication, audit logging, and HIPAA compliance hardening.
5. **Distributed Cloud Infrastructure:** Containerize the application with Docker Compose, deploy PostgreSQL, and orchestrate workers via Celery/Redis.

---

## Z. Academic Context, Credits, and Citation

### Academic Context
- **Project Type:** Final-Year B.Tech Research Capstone Project
- **Academic Year:** 2026
- **Department:** Department of Computer Science & Engineering / Biomedical Informatics
- **Institution:** Amrita Vishwa Vidyapeetham

### BibTeX Citation
```bibtex
@article{genecopilot2026,
  title={{GeneCopilot AI: An Explainable AI and Retrieval-Augmented Generation Framework for Genomic Variant Prioritization and Evidence-Grounded Interpretation}},
  author={{GeneCopilot AI Research Group}},
  journal={{Amrita Vishwa Vidyapeetham Capstone Research Reports}},
  year={2026},
  address={Coimbatore, India}
}
```

### Verified Scientific References
1. **Adzhubei, I. A., et al.** (2010). A method and server for predicting damaging missense mutations. *Nature Methods*, 7(4), 248–249.
2. **Bodunova, N. A., et al.** (2026). Implementation of a dynamic surveillance program for early cancer detection. *Probl Sotsialnoi Gig Zdravookhranenniia Istor Med*, 34(4), 911–916. [PMID: 42850863]
3. **Chen, T., & Guestrin, C.** (2016). XGBoost: A scalable tree boosting system. *ACM SIGKDD*, 785–794.
4. **Grimm, D. G., et al.** (2015). The evaluation of tools used to predict the impact of missense variants is hindered by two types of circularity. *Human Mutation*, 36(5), 513–523.
5. **Ioannidis, N. M., et al.** (2016). REVEL: An ensemble method for predicting the pathogenicity of rare missense variants. *Am J Hum Genet*, 99(4), 877–885.
6. **Karczewski, K. J., et al.** (2020). The mutational constraint spectrum quantified from variation in 141,456 humans. *Nature*, 581(7809), 434–443.
7. **Kim, Y., et al.** (2026). Hyperferritinemia: Pathophysiology, etiologies, and diagnostic approach. *Eur J Haematol*, 116(2), e70285. [PMID: 42559859]
8. **Landrum, M. J., et al.** (2018). ClinVar: Improving access to variant interpretations and supporting evidence. *Nucleic Acids Res*, 46(D1), D1062–D1067.
9. **Lev, T., et al.** (2026). Cell-of-origin shapes tumor subtype in BRCA1-driven malignancies. *bioRxiv*, 2026.09.29.755499. [PMID: 42856270]
10. **Lewis, P., et al.** (2020). Retrieval-augmented generation for knowledge-intensive NLP tasks. *NeurIPS*, 33, 9459–9474.
11. **Lundberg, S. M., & Lee, S. I.** (2017). A unified approach to interpreting model predictions. *NeurIPS*, 30, 4765–4774.
12. **Lyra, P. C. M., et al.** (2026). Large-scale integration of functional assay data for the resolution of germline BRCA1 and BRCA2 variants of uncertain significance. *Am J Hum Genet*, 113(10), 1845–1858. [PMID: 42863474]
13. **McLaren, W., et al.** (2016). The Ensembl Variant Effect Predictor. *Genome Biol*, 17(1), 122.
14. **Ng, P. C., & Henikoff, S.** (2003). SIFT: Predicting amino acid changes that affect protein function. *Nucleic Acids Res*, 31(13), 3812–3814.
15. **Petridis, S., et al.** (2026). Clinical presentation of a patient with hemochromatosis after bariatric surgery with HFE (H63D) mutation. *J Invest Med High Impact Case Rep*, 14, 232470962612865. [PMID: 42572894]
16. **Praneeth, R. N.** (2026). Ferritin normalization is not disease control in HFE-related hemochromatosis. *Eur J Haematol*, 116(1), e70327. [PMID: 42764193]
17. **Rehm, H. L., et al.** (2015). ClinGen—the Clinical Genome Resource. *N Engl J Med*, 372(23), 2235–2242.
18. **Rentzsch, P., et al.** (2019). CADD: Predicting the deleteriousness of variants throughout the human genome. *Nucleic Acids Res*, 47(D1), D886–D894.
19. **Richards, S., et al.** (2015). Standards and guidelines for the interpretation of sequence variants: Joint consensus recommendation of ACMG and AMP. *Genet Med*, 17(5), 405–424.
