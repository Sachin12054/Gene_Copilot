from typing import List, Dict, Any, Optional
from pydantic import BaseModel, Field

class HealthResponse(BaseModel):
    status: str
    project: str = "GeneCopilot AI"
    version: str = "1.0.0"
    model_loaded: bool
    preprocessor_loaded: bool
    clingen_loaded: bool
    database_connected: bool
    timestamp: str

class AnalysisCreateResponse(BaseModel):
    run_id: str
    filename: str
    file_size_bytes: int
    assembly: str
    status: str
    created_at: str
    message: str

class AnalysisRunSummary(BaseModel):
    run_id: str
    filename: str
    file_size_bytes: int
    assembly: str
    status: str
    total_variants: int = 0
    high_priority_count: int = 0
    cohort_type: Optional[str] = "patient_cohort"
    created_at: str
    completed_at: Optional[str] = None
    error_message: Optional[str] = None

class AnalysisListResponse(BaseModel):
    total: int
    runs: List[AnalysisRunSummary]

class ShapContribution(BaseModel):
    feature: str
    feature_value: float
    shap_log_odds: float
    effect_on_score: str
    interpretation: str

class VariantSummary(BaseModel):
    priority_rank: int
    variant_id_norm: str
    rs_id: Optional[str] = None
    source_vcf_id: Optional[str] = None
    clinvar_variation_id: Optional[str] = None
    clinvar_clnsig: Optional[str] = None
    clinvar_review_status: Optional[str] = None
    clinvar_stars: Optional[int] = None
    clinvar_disease_names: Optional[str] = None
    cohort_type: Optional[str] = "patient_cohort"
    rs_id_status: str = "unverified"
    chrom: str
    pos: int
    ref: str
    alt: str
    gene_symbol: str
    consequence: str
    prioritization_score: float
    model_classification: str
    clingen_evidence_status: str
    annotation_status: str
    sequence_change: Optional[str] = None

class VariantListResponse(BaseModel):
    run_id: str
    total_variants: int
    page: int
    page_size: int
    total_pages: int
    variants: List[VariantSummary]

class FeatureAnnotationDetail(BaseModel):
    feature_name: str
    value: Optional[Any] = None
    status: str
    status_label: str
    source: str
    source_assembly: str = "GRCh38"
    reason: Optional[str] = None
    is_missing: bool = False
    allele_confirmed: bool = True

class VariantDetail(BaseModel):
    priority_rank: int
    variant_id_norm: str
    rs_id: Optional[str] = None
    source_vcf_id: Optional[str] = None
    clinvar_variation_id: Optional[str] = None
    clinvar_allele_id: Optional[str] = None
    clinvar_clnsig: Optional[str] = None
    clinvar_review_status: Optional[str] = None
    clinvar_stars: Optional[int] = None
    clinvar_disease_names: Optional[str] = None
    cohort_type: Optional[str] = "patient_cohort"
    rs_id_status: str = "unverified"
    rs_id_details: Optional[str] = None
    chrom: str
    pos: int
    ref: str
    alt: str
    gene_symbol: str
    consequence: str
    prioritization_score: float
    model_classification: str
    annotation_status: str
    clingen_evidence_status: str
    sequence_change: Optional[str] = None
    raw_features: Dict[str, Any]
    top_shap_features: List[ShapContribution]
    raw_feature_details: Optional[Dict[str, FeatureAnnotationDetail]] = None
    feature_details: Optional[Dict[str, FeatureAnnotationDetail]] = None


class GeneEvidenceItem(BaseModel):
    source: str
    evidence_level: str
    gene_symbol: str
    hgnc_id: Optional[str] = None
    disease_label: str
    mondo_id: str
    mode_of_inheritance: str
    classification: str
    expert_panel: str
    report_url: str
    curation_date: Optional[str] = None

class VariantEvidenceItem(BaseModel):
    source: str
    evidence_level: str
    variant_id_norm: str
    rs_id: Optional[str] = None
    gene_symbol: str
    review_status: str
    stars: int
    clinical_significance: str
    consequence_severity: str
    url: str
    exact_allele_verified: Optional[bool] = False
    variation_id: Optional[str] = None
    allele_id: Optional[str] = None
    genome_assembly: Optional[str] = "GRCh38"

class LiteratureEvidenceItem(BaseModel):
    pmid: str
    title: str
    journal: Optional[str] = None
    publication_year: Optional[str] = None
    doi: Optional[str] = None
    pubmed_url: str
    abstract: Optional[str] = None
    query: Optional[str] = None
    relevance_tier: Optional[str] = "gene_level_evidence"
    relevance_rationale: Optional[str] = ""

class SelectModelRequest(BaseModel):
    model_name: str

class LlmStatusResponse(BaseModel):
    provider: str
    is_connected: bool
    is_available: bool
    generation_ready: bool = False
    probe_status: str = "untested"
    probe_latency_ms: Optional[float] = None
    last_probe_time: Optional[float] = None
    probe_timestamp: Optional[str] = None
    selected_model: str
    installed_models: List[str]
    status: str
    error_message: Optional[str] = None

class EvidenceResponse(BaseModel):
    query: Dict[str, Any]
    evidence_sufficiency: str
    has_conflicting_assertions: bool
    conflict_details: List[str]
    gene_level_evidence: List[GeneEvidenceItem]
    variant_specific_evidence: List[VariantEvidenceItem]
    literature_evidence: List[LiteratureEvidenceItem]
    grounded_summary_markdown: str
    retrieval_timestamp: str
    caveats: List[str]

class ConflictRecord(BaseModel):
    source: str
    assertion: str
    normalized_category: str
    stars: int = 0
    review_status: Optional[str] = ""
    url: Optional[str] = ""

class ConflictReport(BaseModel):
    has_conflict: bool
    severity: str
    conflict_type: str
    summary: str
    recommendation: str
    distinct_categories: List[str]
    total_records_analyzed: int
    records: List[ConflictRecord]

class CitationAudit(BaseModel):
    is_valid: bool
    has_hallucinations: bool
    supported_pmids: List[str]
    unsupported_pmids: List[str]
    supported_mondos: List[str]
    unsupported_mondos: List[str]
    total_citations_found: int
    valid_pool_size: int

class ExplanationResponse(BaseModel):
    variant_id: str
    gene_symbol: str
    model_prioritization_score: float
    provider: str
    explanation_markdown: str
    citation_audit: CitationAudit
    conflict_status: str

class ChatMessageRequest(BaseModel):
    message: str
    variant_id: Optional[str] = None

class ChatMessageResponse(BaseModel):
    run_id: str
    variant_id: Optional[str] = None
    reply: str
    provider: str
    citation_audit: Optional[CitationAudit] = None
    turn_count: int

