"use client";

import { useEffect, useState, useTransition } from "react";
import { useParams, useRouter } from "next/navigation";
import Link from "next/link";
import {
  Activity,
  ArrowLeft,
  BarChart3,
  BookOpen,
  CheckCircle2,
  Clock,
  Download,
  ExternalLink,
  Eye,
  FileCode2,
  FileSpreadsheet,
  Filter,
  RefreshCw,
  Search,
  SlidersHorizontal,
  XCircle,
  Dna,
  Layers,
  Bot,
  Sparkles,
} from "lucide-react";
import { api } from "@/lib/api";
import {
  AnalysisSummary,
  VariantListResponse,
  VariantSummary,
  VariantDetail,
} from "@/types";
import VariantDetailModal from "@/components/VariantDetailModal";
import EvidenceModal from "@/components/EvidenceModal";
import AnalysisChatDrawer from "@/components/AnalysisChatDrawer";

export default function AnalysisDetailPage() {
  const params = useParams();
  const router = useRouter();
  const runId = params.id as string;

  const [analysis, setAnalysis] = useState<AnalysisSummary | null>(null);
  const [variantsData, setVariantsData] = useState<VariantListResponse | null>(null);
  const [loadingAnalysis, setLoadingAnalysis] = useState(true);
  const [loadingVariants, setLoadingVariants] = useState(true);
  const [error, setError] = useState<string | null>(null);

  // Filters & Pagination
  const [page, setPage] = useState(1);
  const [pageSize, setPageSize] = useState(25);
  const [minScore, setMinScore] = useState<number>(0.0);
  const [consequenceFilter, setConsequenceFilter] = useState("");
  const [searchTerm, setSearchTerm] = useState("");

  // Modals
  const [selectedVariantDetail, setSelectedVariantDetail] = useState<VariantDetail | null>(null);
  const [loadingDetail, setLoadingDetail] = useState(false);
  const [evidenceTargetVariant, setEvidenceTargetVariant] = useState<string | null>(null);
  const [isChatOpen, setIsChatOpen] = useState(false);

  // Poll analysis run status until completed
  useEffect(() => {
    if (!runId) return;

    let timer: NodeJS.Timeout;
    const fetchRunStatus = async () => {
      try {
        const record = await api.getAnalysis(runId);
        setAnalysis(record);
        setLoadingAnalysis(false);

        if (record.status === "pending" || record.status === "processing") {
          timer = setTimeout(fetchRunStatus, 2000);
        } else if (record.status === "failed") {
          setError(record.error_message || "Analysis execution failed.");
        }
      } catch (err: any) {
        setError(err.message || "Failed to load analysis run status.");
        setLoadingAnalysis(false);
      }
    };

    fetchRunStatus();
    return () => clearTimeout(timer);
  }, [runId]);

  // Load variants when completed
  const loadVariants = async () => {
    if (!runId || analysis?.status !== "completed") return;

    try {
      setLoadingVariants(true);
      const res = await api.getVariants(runId, {
        page,
        page_size: pageSize,
        min_score: minScore > 0 ? minScore : undefined,
        consequence: consequenceFilter || undefined,
        search: searchTerm.trim() || undefined,
      });
      setVariantsData(res);
    } catch (err: any) {
      console.error(err);
    } finally {
      setLoadingVariants(false);
    }
  };

  useEffect(() => {
    if (analysis?.status === "completed") {
      loadVariants();
    }
  }, [analysis?.status, page, pageSize, minScore, consequenceFilter, searchTerm]);

  // Open SHAP variant details
  const handleInspectVariant = async (variantId: string) => {
    try {
      setLoadingDetail(true);
      const detail = await api.getVariantDetail(runId, variantId);
      setSelectedVariantDetail(detail);
    } catch (err: any) {
      alert("Failed to fetch variant details: " + err.message);
    } finally {
      setLoadingDetail(false);
    }
  };

  return (
    <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-8 w-full space-y-6">
      {/* Back button and breadcrumb */}
      <div className="flex items-center justify-between">
        <Link
          href="/dashboard"
          className="inline-flex items-center gap-1.5 text-xs font-semibold text-slate-500 hover:text-slate-800 transition"
        >
          <ArrowLeft className="w-4 h-4" />
          <span>Back to Dashboard</span>
        </Link>
        <span className="text-xs text-slate-400 font-mono">Run: {runId}</span>
      </div>

      {/* Analysis Status Banner / Header */}
      <div className="bg-white p-6 rounded-3xl border border-slate-200/90 shadow-sm space-y-6">
        <div className="flex flex-col md:flex-row md:items-center justify-between gap-4">
          <div className="space-y-1">
            <div className="flex items-center gap-3">
              <h1 className="text-2xl font-extrabold text-slate-900 tracking-tight font-mono">
                {runId}
              </h1>
              {analysis?.status === "completed" && (
                <span className="inline-flex items-center gap-1 px-3 py-1 rounded-full text-xs font-semibold bg-emerald-50 text-emerald-700 border border-emerald-200">
                  <CheckCircle2 className="w-3.5 h-3.5" /> Completed
                </span>
              )}
              {analysis?.status === "processing" && (
                <span className="inline-flex items-center gap-1 px-3 py-1 rounded-full text-xs font-semibold bg-sky-50 text-sky-700 border border-sky-200">
                  <RefreshCw className="w-3.5 h-3.5 animate-spin" /> Processing ML Inference
                </span>
              )}
              {analysis?.status === "pending" && (
                <span className="inline-flex items-center gap-1 px-3 py-1 rounded-full text-xs font-semibold bg-amber-50 text-amber-700 border border-amber-200">
                  <Clock className="w-3.5 h-3.5" /> In Queue
                </span>
              )}
              {analysis?.status === "failed" && (
                <span className="inline-flex items-center gap-1 px-3 py-1 rounded-full text-xs font-semibold bg-rose-50 text-rose-700 border border-rose-200">
                  <XCircle className="w-3.5 h-3.5" /> Execution Failed
                </span>
              )}
            </div>
            <p className="text-xs text-slate-500">
              Source VCF: <strong className="text-slate-700">{analysis?.filename || "Loading..."}</strong> | Submitted: {analysis?.created_at ? new Date(analysis.created_at).toLocaleString() : "-"}
            </p>
          </div>

          {/* Export Buttons */}
          {analysis?.status === "completed" && (
            <div className="flex flex-wrap items-center gap-2">
              <a
                href={api.getReportDownloadUrl(runId, "csv")}
                download
                className="inline-flex items-center gap-1.5 px-3 py-2 rounded-xl border border-slate-300 bg-white text-xs font-semibold text-slate-700 hover:bg-slate-50 transition shadow-sm"
              >
                <FileSpreadsheet className="w-3.5 h-3.5 text-emerald-600" />
                <span>Export CSV</span>
              </a>
              <a
                href={api.getReportDownloadUrl(runId, "json")}
                download
                className="inline-flex items-center gap-1.5 px-3 py-2 rounded-xl border border-slate-300 bg-white text-xs font-semibold text-slate-700 hover:bg-slate-50 transition shadow-sm"
              >
                <FileCode2 className="w-3.5 h-3.5 text-sky-600" />
                <span>Export JSON</span>
              </a>
              <a
                href={api.getReportDownloadUrl(runId, "html")}
                target="_blank"
                rel="noopener noreferrer"
                className="inline-flex items-center gap-1.5 px-3 py-2 rounded-xl bg-slate-900 text-xs font-semibold text-white hover:bg-slate-800 transition shadow-sm"
              >
                <Download className="w-3.5 h-3.5" />
                <span>Download Report (HTML)</span>
              </a>
            </div>
          )}
        </div>

        {/* Quick summary metrics */}
        {analysis?.status === "completed" && (
          <div className="grid grid-cols-2 sm:grid-cols-4 gap-4 pt-4 border-t border-slate-100">
            <div className="space-y-0.5">
              <span className="text-[11px] font-semibold text-slate-500 uppercase tracking-wider">Total Variants</span>
              <div className="text-xl font-bold text-slate-900">{analysis.total_variants}</div>
            </div>
            <div className="space-y-0.5">
              <span className="text-[11px] font-semibold text-slate-500 uppercase tracking-wider">Prioritized Cohort</span>
              <div className="text-xl font-bold text-amber-600">{analysis.prioritized_count}</div>
            </div>
            <div className="space-y-0.5">
              <span className="text-[11px] font-semibold text-slate-500 uppercase tracking-wider">Reference Assembly</span>
              <div className="text-xl font-bold text-indigo-600">GRCh38</div>
            </div>
            <div className="space-y-0.5">
              <span className="text-[11px] font-semibold text-slate-500 uppercase tracking-wider">Execution Time</span>
              <div className="text-xl font-bold text-slate-700">
                {analysis.execution_time_seconds ? `${analysis.execution_time_seconds.toFixed(2)}s` : "-"}
              </div>
            </div>
          </div>
        )}
      </div>

      {/* Error state */}
      {error && (
        <div className="p-6 rounded-3xl bg-rose-50 border border-rose-200 text-rose-800 text-xs space-y-2">
          <div className="flex items-center gap-2 font-bold text-sm">
            <XCircle className="w-4 h-4 text-rose-600" />
            <span>Analysis Job Error</span>
          </div>
          <p className="leading-relaxed font-mono">{error}</p>
        </div>
      )}

      {/* Processing State */}
      {analysis && (analysis.status === "processing" || analysis.status === "pending") && (
        <div className="p-16 rounded-3xl bg-white border border-slate-200 text-center space-y-4 shadow-sm">
          <RefreshCw className="w-10 h-10 animate-spin text-sky-600 mx-auto" />
          <div className="space-y-1">
            <h3 className="font-bold text-slate-800 text-lg">Inference in Progress...</h3>
            <p className="text-xs text-slate-500 max-w-md mx-auto">
              Normalizing coordinates, fetching VEP annotations, executing XGBoost gene-heldout model, and calculating TreeExplainer SHAP attributions.
            </p>
          </div>
        </div>
      )}

      {/* Completed Results Table & Controls */}
      {analysis?.status === "completed" && (() => {
        const isClinVarCohort = analysis?.cohort_type === "clinvar_catalogue" || variantsData?.variants.some((v) => !!v.clinvar_clnsig);
        return (
        <div className="space-y-4">
          {/* ClinVar Catalogue Ingestion Banner */}
          {isClinVarCohort && (
            <div className="p-4 rounded-2xl bg-amber-50/90 border border-amber-200/90 shadow-sm flex items-start gap-3">
              <Sparkles className="w-5 h-5 text-amber-700 mt-0.5 shrink-0" />
              <div className="text-xs space-y-1">
                <div className="font-bold text-amber-950 flex items-center gap-2 flex-wrap">
                  <span>ClinVar Reference Catalogue (Curated Ground Truth Preserved)</span>
                  <span className="px-2 py-0.5 rounded-full bg-amber-200 text-amber-900 text-[10px] font-bold uppercase tracking-wider">
                    Authoritative Annotations
                  </span>
                </div>
                <p className="text-amber-900/90 leading-relaxed">
                  This analysis was ingested as an authoritative ClinVar reference catalogue. In-silico XGBoost prioritization scores represent mathematical ranking features and do NOT override, replace, or modify authoritative ClinVar consensus classifications.
                </p>
              </div>
            </div>
          )}

          <div className="bg-white rounded-3xl border border-slate-200/90 shadow-sm overflow-hidden space-y-4">
          {/* Controls Bar */}
          <div className="p-5 border-b border-slate-100 flex flex-col lg:flex-row lg:items-center justify-between gap-4">
            <div className="flex flex-wrap items-center gap-3">
              {/* Search */}
              <div className="relative w-64">
                <Search className="w-4 h-4 text-slate-400 absolute left-3 top-1/2 -translate-y-1/2" />
                <input
                  type="text"
                  placeholder="Filter gene, rsID, or coords..."
                  value={searchTerm}
                  onChange={(e) => {
                    setSearchTerm(e.target.value);
                    setPage(1);
                  }}
                  className="w-full pl-9 pr-3 py-1.5 text-xs rounded-xl border border-slate-200 focus:outline-none focus:ring-2 focus:ring-sky-500"
                />
              </div>

              {/* Min Score filter */}
              <div className="flex items-center gap-2 text-xs">
                <span className="text-slate-500 font-medium">Min Score:</span>
                <select
                  value={minScore}
                  onChange={(e) => {
                    setMinScore(parseFloat(e.target.value));
                    setPage(1);
                  }}
                  className="px-2.5 py-1.5 text-xs rounded-xl border border-slate-200 bg-white font-medium focus:outline-none focus:ring-2 focus:ring-sky-500"
                >
                  <option value={0.0}>All Scores (0.0+)</option>
                  <option value={0.5}>&ge; 0.50 (Prioritized Candidates)</option>
                  <option value={0.75}>&ge; 0.75 (High Confidence)</option>
                </select>
              </div>

              {/* Consequence filter */}
              <div className="flex items-center gap-2 text-xs">
                <span className="text-slate-500 font-medium">Consequence:</span>
                <select
                  value={consequenceFilter}
                  onChange={(e) => {
                    setConsequenceFilter(e.target.value);
                    setPage(1);
                  }}
                  className="px-2.5 py-1.5 text-xs rounded-xl border border-slate-200 bg-white font-medium focus:outline-none focus:ring-2 focus:ring-sky-500"
                >
                  <option value="">All Types</option>
                  <option value="frameshift_variant">Frameshift</option>
                  <option value="missense_variant">Missense</option>
                  <option value="synonymous_variant">Synonymous</option>
                  <option value="inframe_deletion">Inframe Deletion</option>
                  <option value="stop_gained">Stop Gained</option>
                </select>
              </div>
            </div>

            {/* Total Results Count */}
            <div className="text-xs text-slate-500">
              Showing {variantsData?.variants.length ?? 0} of {variantsData?.total_variants ?? 0} variants
            </div>
          </div>

          {/* Table */}
          {loadingVariants ? (
            <div className="p-16 text-center text-slate-400 flex flex-col items-center gap-2">
              <RefreshCw className="w-6 h-6 animate-spin text-sky-600" />
              <span className="text-xs">Loading prioritized variant records...</span>
            </div>
          ) : !variantsData || variantsData.variants.length === 0 ? (
            <div className="p-12 text-center text-slate-400 text-xs">
              No variants match the selected filters.
            </div>
          ) : (
            <div className="overflow-x-auto">
              <table className="w-full text-left text-xs">
                <thead className="bg-slate-50 text-slate-600 font-semibold uppercase tracking-wider border-b border-slate-200">
                  <tr>
                    <th className="py-3 px-4 w-14 text-center">Rank</th>
                    <th className="py-3 px-4">Variant ID (GRCh38)</th>
                    <th className="py-3 px-4">dbSNP rsID</th>
                    <th className="py-3 px-4">Gene</th>
                    <th className="py-3 px-4">Consequence</th>
                    {isClinVarCohort && <th className="py-3 px-4">ClinVar Classification</th>}
                    <th className="py-3 px-4 w-48">Model Prioritization Score</th>
                    <th className="py-3 px-4">ClinGen Validity</th>
                    <th className="py-3 px-4 text-right">Actions</th>
                  </tr>
                </thead>
                <tbody className="divide-y divide-slate-100">
                  {variantsData.variants.map((v) => {
                    const isPrioritized = v.prioritization_score >= 0.5;
                    return (
                      <tr key={v.variant_id_norm} className="hover:bg-slate-50/70 transition">
                        <td className="py-3 px-4 text-center font-bold text-slate-500">
                          #{v.priority_rank}
                        </td>
                        <td className="py-3 px-4">
                          <span className="font-mono font-semibold text-slate-900">
                            {v.variant_id_norm}
                          </span>
                        </td>
                        <td className="py-3 px-4">
                          {v.rs_id && v.rs_id_status === "confirmed" ? (
                            <a
                              href={`https://www.ncbi.nlm.nih.gov/snp/${v.rs_id}`}
                              target="_blank"
                              rel="noopener noreferrer"
                              className="inline-flex items-center gap-1 px-2 py-0.5 rounded font-mono text-[11px] font-medium bg-sky-50 text-sky-700 border border-sky-200 hover:bg-sky-100 transition group"
                              title="Authoritative confirmed dbSNP record"
                            >
                              <span>{v.rs_id}</span>
                              <ExternalLink className="w-2.5 h-2.5 text-sky-500 opacity-70 group-hover:opacity-100" />
                            </a>
                          ) : (v.source_vcf_id || v.rs_id) && (v.rs_id_status === "unverified" || v.rs_id_status === "mismatch") ? (
                            <span
                              className="inline-flex items-center gap-1 px-2 py-0.5 rounded font-mono text-[11px] font-medium bg-amber-50 text-amber-800 border border-amber-200"
                              title={
                                v.source_vcf_id
                                  ? `Source VCF ID: ${v.source_vcf_id} (Unverified for this specific allele)`
                                  : "Unverified identifier"
                              }
                            >
                              <span>{v.rs_id || v.source_vcf_id}</span>
                              <span className="text-[9px] uppercase px-1 py-0.2 bg-amber-200/80 rounded text-amber-900 font-bold">
                                Unverified
                              </span>
                            </span>
                          ) : v.rs_id ? (
                            <span className="inline-flex items-center px-2 py-0.5 rounded font-mono text-[11px] font-medium bg-sky-50 text-sky-700 border border-sky-200">
                              {v.rs_id}
                            </span>
                          ) : (
                            <span className="font-mono text-[11px] text-slate-400 italic">
                              Novel / Unassigned
                            </span>
                          )}
                        </td>
                        <td className="py-3 px-4 font-bold text-slate-900">
                          {v.gene_symbol}
                        </td>
                        <td className="py-3 px-4">
                          <span className="px-2 py-0.5 rounded-md text-[11px] font-medium bg-slate-100 text-slate-700">
                            {v.consequence}
                          </span>
                        </td>
                        {isClinVarCohort && (
                          <td className="py-3 px-4">
                            {v.clinvar_clnsig ? (
                              <div className="space-y-0.5">
                                <span
                                  className={`inline-flex items-center gap-1 px-2 py-0.5 rounded text-[11px] font-semibold ${
                                    v.clinvar_clnsig.toLowerCase().includes("pathogenic") && !v.clinvar_clnsig.toLowerCase().includes("conflicting")
                                      ? "bg-rose-50 text-rose-700 border border-rose-200"
                                      : v.clinvar_clnsig.toLowerCase().includes("benign")
                                      ? "bg-emerald-50 text-emerald-700 border border-emerald-200"
                                      : v.clinvar_clnsig.toLowerCase().includes("uncertain")
                                      ? "bg-amber-50 text-amber-800 border border-amber-200"
                                      : "bg-purple-50 text-purple-700 border border-purple-200"
                                  }`}
                                >
                                  <span>{v.clinvar_clnsig}</span>
                                  {v.clinvar_stars !== undefined && v.clinvar_stars !== null && (
                                    <span className="text-amber-500 font-bold ml-0.5">
                                      {"★".repeat(v.clinvar_stars)}{"☆".repeat(Math.max(0, 4 - v.clinvar_stars))}
                                    </span>
                                  )}
                                </span>
                                {v.clinvar_variation_id && (
                                  <span className="block font-mono text-[10px] text-slate-400">
                                    VarID: {v.clinvar_variation_id}
                                  </span>
                                )}
                              </div>
                            ) : (
                              <span className="text-[11px] text-slate-400 italic">Uncurated</span>
                            )}
                          </td>
                        )}
                        <td className="py-3 px-4">
                          <div className="space-y-1">
                            <div className="flex items-center justify-between font-mono font-bold text-xs">
                              <span className={isPrioritized ? "text-amber-700" : "text-slate-600"}>
                                {v.prioritization_score.toFixed(4)}
                              </span>
                              <span className="text-[10px] font-sans font-medium text-slate-400">
                                {isPrioritized ? "High Priority" : "Lower Priority"}
                              </span>
                            </div>
                            <div className="w-full bg-slate-100 h-1.5 rounded-full overflow-hidden">
                              <div
                                className={`h-full rounded-full ${
                                  isPrioritized
                                    ? "bg-gradient-to-r from-amber-500 to-rose-500"
                                    : "bg-sky-400"
                                }`}
                                style={{ width: `${v.prioritization_score * 100}%` }}
                              />
                            </div>
                          </div>
                        </td>
                        <td className="py-3 px-4">
                          <span
                            className={`px-2 py-0.5 rounded text-[11px] font-semibold ${
                              v.clingen_evidence_status === "Definitive"
                                ? "bg-indigo-50 text-indigo-700 border border-indigo-200"
                                : v.clingen_evidence_status.includes("Curated")
                                ? "bg-emerald-50 text-emerald-700 border border-emerald-200"
                                : "bg-slate-50 text-slate-500 border border-slate-200"
                            }`}
                          >
                            {v.clingen_evidence_status}
                          </span>
                        </td>
                        <td className="py-3 px-4 text-right space-x-1.5 whitespace-nowrap">
                          <button
                            onClick={() => handleInspectVariant(v.variant_id_norm)}
                            disabled={loadingDetail}
                            className="inline-flex items-center gap-1 px-2.5 py-1 rounded-lg bg-sky-50 text-sky-700 hover:bg-sky-100 font-semibold text-xs transition"
                          >
                            <Eye className="w-3.5 h-3.5" />
                            <span>SHAP</span>
                          </button>
                          <button
                            onClick={() => setEvidenceTargetVariant(v.variant_id_norm)}
                            className="inline-flex items-center gap-1 px-2.5 py-1 rounded-lg bg-indigo-50 text-indigo-700 hover:bg-indigo-100 font-semibold text-xs transition"
                          >
                            <BookOpen className="w-3.5 h-3.5" />
                            <span>Evidence</span>
                          </button>
                        </td>
                      </tr>
                    );
                  })}
                </tbody>
              </table>
            </div>
          )}

          {/* Pagination Controls */}
          {variantsData && variantsData.total_pages > 1 && (
            <div className="p-4 border-t border-slate-100 flex items-center justify-between text-xs text-slate-500">
              <div className="flex items-center gap-2">
                <span>Page</span>
                <span className="font-bold text-slate-800">{page}</span>
                <span>of</span>
                <span className="font-bold text-slate-800">{variantsData.total_pages}</span>
              </div>
              <div className="flex items-center gap-2">
                <button
                  onClick={() => setPage((p) => Math.max(1, p - 1))}
                  disabled={page <= 1}
                  className="px-3 py-1.5 rounded-xl border border-slate-200 bg-white font-semibold text-slate-700 hover:bg-slate-50 disabled:opacity-40 transition shadow-sm"
                >
                  Previous
                </button>
                <button
                  onClick={() => setPage((p) => Math.min(variantsData.total_pages, p + 1))}
                  disabled={page >= variantsData.total_pages}
                  className="px-3 py-1.5 rounded-xl border border-slate-200 bg-white font-semibold text-slate-700 hover:bg-slate-50 disabled:opacity-40 transition shadow-sm"
                >
                  Next
                </button>
              </div>
            </div>
          )}
          </div>
        </div>
        );
      })()}

      {/* Modals & Chat Drawer */}
      <VariantDetailModal
        runId={runId}
        variant={selectedVariantDetail}
        onClose={() => setSelectedVariantDetail(null)}
        onOpenEvidence={(vid) => setEvidenceTargetVariant(vid)}
      />

      <EvidenceModal
        runId={runId}
        variantId={evidenceTargetVariant}
        onClose={() => setEvidenceTargetVariant(null)}
      />

      <AnalysisChatDrawer
        runId={runId}
        variantId={selectedVariantDetail?.variant_id_norm || null}
        isOpen={isChatOpen}
        onClose={() => setIsChatOpen(false)}
      />

      {/* Floating Research Copilot Button */}
      <button
        onClick={() => setIsChatOpen(true)}
        className="fixed bottom-6 right-6 z-40 inline-flex items-center gap-2 px-4 py-3 rounded-2xl bg-gradient-to-r from-sky-600 to-indigo-600 text-white font-semibold text-xs shadow-xl shadow-sky-600/30 hover:scale-105 active:scale-95 transition"
      >
        <Bot className="w-4 h-4 animate-bounce" />
        <span>Research Copilot</span>
      </button>
    </div>
  );
}
