export interface AnalysisHealth {
  status: string;
  timestamp: string;
  models_loaded: {
    xgboost: boolean;
    preprocessor: boolean;
  };
  databases_available: {
    clingen: boolean;
    clinvar_candidates: boolean;
    pubmed_cache: boolean;
    vep_cache: boolean;
  };
  supported_assembly: string;
}

export interface AnalysisSummary {
  run_id: string;
  status: "pending" | "processing" | "completed" | "failed";
  created_at: string;
  completed_at?: string | null;
  filename: string;
  total_variants: number;
  prioritized_count: number;
  cohort_type?: "clinvar_catalogue" | "patient_cohort" | string;
  error_message?: string | null;
  execution_time_seconds?: number | null;
}

export interface DashboardMetrics {
  total_analyses: number;
  completed_analyses: number;
  total_variants_processed: number;
  total_high_priority_candidates: number;
  recent_runs: AnalysisSummary[];
}

export interface ShapContribution {
  feature: string;
  feature_value?: number | null;
  shap_log_odds: number;
  effect_on_score: string;
  interpretation: string;
}

export interface VariantSummary {
  priority_rank: number;
  variant_id_norm: string;
  rs_id?: string | null;
  source_vcf_id?: string | null;
  clinvar_variation_id?: string | null;
  clinvar_clnsig?: string | null;
  clinvar_review_status?: string | null;
  clinvar_stars?: number | null;
  clinvar_disease_names?: string | null;
  cohort_type?: string | null;
  rs_id_status?: "confirmed" | "unverified" | "mismatch" | "novel";
  chrom: string;
  pos: number;
  ref: string;
  alt: string;
  gene_symbol: string;
  consequence: string;
  prioritization_score: number;
  model_classification: string;
  clingen_evidence_status: string;
  annotation_status?: string;
  sequence_change?: string | null;
}

export interface FeatureAnnotationDetail {
  feature_name: string;
  value?: any;
  status: "available" | "not_applicable" | "not_found" | "lookup_failed" | "not_retrieved";
  status_label: string;
  source: string;
  source_assembly?: string;
  reason?: string | null;
  is_missing: boolean;
  allele_confirmed: boolean;
}

export interface VariantDetail {
  priority_rank: number;
  variant_id_norm: string;
  rs_id?: string | null;
  source_vcf_id?: string | null;
  clinvar_variation_id?: string | null;
  clinvar_allele_id?: string | null;
  clinvar_clnsig?: string | null;
  clinvar_review_status?: string | null;
  clinvar_stars?: number | null;
  clinvar_disease_names?: string | null;
  cohort_type?: string | null;
  rs_id_status?: "confirmed" | "unverified" | "mismatch" | "novel";
  rs_id_details?: string | null;
  chrom: string;
  pos: number;
  ref: string;
  alt: string;
  gene_symbol: string;
  consequence: string;
  prioritization_score: number;
  model_classification: string;
  annotation_status: string;
  clingen_evidence_status: string;
  sequence_change?: string | null;
  raw_features: Record<string, any>;
  top_shap_features: ShapContribution[];
  raw_feature_details?: Record<string, FeatureAnnotationDetail>;
  feature_details?: Record<string, FeatureAnnotationDetail>;
}

export interface VariantListResponse {
  run_id: string;
  total_variants: number;
  page: number;
  page_size: number;
  total_pages: number;
  variants: VariantSummary[];
}

export interface GeneEvidenceItem {
  source: string;
  evidence_level: string;
  gene_symbol: string;
  hgnc_id?: string | null;
  disease_label: string;
  mondo_id: string;
  mode_of_inheritance: string;
  classification: string;
  expert_panel: string;
  report_url: string;
  curation_date?: string | null;
}

export interface VariantEvidenceItem {
  source: string;
  evidence_level: string;
  variant_id_norm: string;
  rs_id?: string | null;
  gene_symbol: string;
  review_status: string;
  stars: number;
  clinical_significance: string;
  consequence_severity: string;
  url: string;
  exact_allele_verified?: boolean;
  variation_id?: string | null;
  allele_id?: string | null;
  genome_assembly?: string | null;
}

export interface LiteratureEvidenceItem {
  pmid: string;
  title: string;
  journal?: string | null;
  publication_year?: string | null;
  doi?: string | null;
  pubmed_url: string;
  abstract?: string | null;
  query?: string | null;
  relevance_tier?: "direct_variant_evidence" | "gene_level_evidence" | "related_biological_context" | "relevance_not_established";
  relevance_rationale?: string;
}

export interface EvidenceResponse {
  query: Record<string, any>;
  evidence_sufficiency: string;
  has_conflicting_assertions: boolean;
  conflict_details: string[];
  gene_level_evidence: GeneEvidenceItem[];
  variant_specific_evidence: VariantEvidenceItem[];
  literature_evidence: LiteratureEvidenceItem[];
  grounded_summary_markdown: string;
  retrieval_timestamp: string;
  caveats: string[];
}

export interface ConflictRecord {
  source: string;
  assertion: string;
  normalized_category: string;
  stars: number;
  review_status?: string;
  url?: string;
}

export interface ConflictReport {
  has_conflict: boolean;
  severity: "NONE" | "LOW" | "MODERATE" | "HIGH";
  conflict_type: string;
  summary: string;
  recommendation: string;
  distinct_categories: string[];
  total_records_analyzed: number;
  records: ConflictRecord[];
}

export interface CitationAudit {
  is_valid: boolean;
  has_hallucinations: boolean;
  supported_pmids: string[];
  unsupported_pmids: string[];
  supported_mondos: string[];
  unsupported_mondos: string[];
  total_citations_found: number;
  valid_pool_size: number;
}

export interface ExplanationResponse {
  variant_id: string;
  gene_symbol: string;
  model_prioritization_score: number;
  provider: string;
  explanation_markdown: string;
  citation_audit: CitationAudit;
  conflict_status: string;
}

export interface ChatMessageResponse {
  run_id: string;
  variant_id?: string | null;
  reply: string;
  provider: string;
  citation_audit?: CitationAudit | null;
  turn_count: number;
}

export interface LlmStatusResponse {
  provider: string;
  is_connected: boolean;
  is_available: boolean;
  generation_ready?: boolean;
  probe_status?: string;
  probe_latency_ms?: number | null;
  last_probe_time?: number | null;
  probe_timestamp?: string | null;
  selected_model: string;
  installed_models: string[];
  status: "ready" | "connected" | "generation_failed" | "disconnected" | "model_missing" | string;
  error_message?: string | null;
}

export interface SelectModelResponse {
  provider: string;
  is_connected: boolean;
  is_available: boolean;
  generation_ready?: boolean;
  probe_status?: string;
  probe_latency_ms?: number | null;
  last_probe_time?: number | null;
  probe_timestamp?: string | null;
  selected_model: string;
  installed_models: string[];
  status: string;
  error_message?: string | null;
}

