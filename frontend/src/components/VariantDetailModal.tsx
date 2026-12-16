"use client";

import { VariantDetail } from "@/types";
import ExplanationPanel from "@/components/ExplanationPanel";
import {
  X,
  Dna,
  BarChart3,
  HelpCircle,
  BookOpen,
  ArrowUpRight,
  TrendingUp,
  TrendingDown,
  Info,
  CheckCircle2,
  AlertCircle,
  AlertTriangle,
  ExternalLink,
} from "lucide-react";


interface VariantDetailModalProps {
  runId?: string;
  variant: VariantDetail | null;
  onClose: () => void;
  onOpenEvidence: (variantId: string) => void;
}

export default function VariantDetailModal({
  runId,
  variant,
  onClose,
  onOpenEvidence,
}: VariantDetailModalProps) {
  if (!variant) return null;

  const isHighPriority = variant.prioritization_score >= 0.5;

  return (
    <div className="fixed inset-0 z-50 flex items-center justify-center p-4 sm:p-6 bg-slate-900/60 backdrop-blur-sm overflow-y-auto animate-in fade-in duration-200">
      <div className="bg-white rounded-3xl border border-slate-200 shadow-2xl max-w-4xl w-full max-h-[90vh] flex flex-col overflow-hidden">
        {/* Header */}
        <div className="p-6 border-b border-slate-100 flex items-start justify-between gap-4 bg-slate-50/60">
          <div className="space-y-1">
            <div className="flex items-center gap-2">
              <span className="px-2 py-0.5 rounded-md bg-slate-200 text-slate-800 text-xs font-mono font-bold">
                Rank #{variant.priority_rank}
              </span>
              <span className="font-bold text-lg text-slate-900 font-mono">
                {variant.variant_id_norm}
              </span>
              {variant.rs_id && variant.rs_id_status === "confirmed" ? (
                <a
                  href={`https://www.ncbi.nlm.nih.gov/snp/${variant.rs_id}`}
                  target="_blank"
                  rel="noopener noreferrer"
                  className="inline-flex items-center gap-1 px-2 py-0.5 rounded-md bg-sky-100 text-sky-800 text-xs font-mono font-semibold hover:bg-sky-200 transition"
                  title="Authoritative confirmed dbSNP record"
                >
                  <span>{variant.rs_id}</span>
                  <ExternalLink className="w-3 h-3 text-sky-600" />
                </a>
              ) : (variant.source_vcf_id || variant.rs_id) && (variant.rs_id_status === "unverified" || variant.rs_id_status === "mismatch") ? (
                <span
                  className="inline-flex items-center gap-1 px-2 py-0.5 rounded-md bg-amber-100 text-amber-800 text-xs font-mono font-semibold border border-amber-200"
                  title={
                    variant.source_vcf_id
                      ? `Source VCF ID: ${variant.source_vcf_id} (Unverified for this specific allele)`
                      : "Unverified identifier"
                  }
                >
                  <span>{variant.rs_id || variant.source_vcf_id}</span>
                  <span className="text-[9px] uppercase px-1 py-0.2 bg-amber-200 text-amber-900 rounded font-bold">
                    Unverified
                  </span>
                </span>
              ) : variant.rs_id ? (
                <span className="px-2 py-0.5 rounded-md bg-sky-100 text-sky-800 text-xs font-mono font-semibold">
                  {variant.rs_id}
                </span>
              ) : null}
            </div>
            <p className="text-xs text-slate-500 flex flex-wrap items-center gap-x-2 gap-y-1">
              <span>Assembly: <strong className="text-slate-800">GRCh38</strong></span>
              <span>•</span>
              <span>Locus: <strong className="text-slate-800 font-mono">chr{variant.chrom}:{variant.pos}</strong></span>
              <span>•</span>
              <span>Alleles: <strong className="text-slate-800 font-mono">{variant.ref}&gt;{variant.alt}</strong></span>
              <span>•</span>
              <span>Gene: <strong className="text-slate-800">{variant.gene_symbol}</strong></span>
              <span>•</span>
              <span>Consequence: <strong className="text-slate-800">{variant.consequence}</strong></span>
              <span>•</span>
              <span>ClinGen: <strong className="text-slate-800">{variant.clingen_evidence_status}</strong></span>
              {variant.clinvar_clnsig && (
                <>
                  <span>•</span>
                  <span>ClinVar: <strong className="text-slate-800">{variant.clinvar_clnsig}</strong></span>
                </>
              )}
            </p>
            {variant.sequence_change && (
              <p className="text-xs font-mono text-indigo-700 bg-indigo-50/70 px-2.5 py-1 rounded-md border border-indigo-200 mt-1">
                Derived Event: {variant.sequence_change}
              </p>
            )}
          </div>

          <button
            onClick={onClose}
            aria-label="Close modal"
            className="p-1.5 rounded-xl hover:bg-slate-200 text-slate-400 hover:text-slate-700 transition shrink-0"
          >
            <X className="w-5 h-5" />
          </button>
        </div>

        {/* Scrollable Content */}
        <div className="p-6 space-y-6 overflow-y-auto flex-1">
          {/* Section: ClinVar Curated Clinical Significance (When Present) */}
          {variant.clinvar_clnsig && (
            <div className="p-5 rounded-2xl border border-indigo-200 bg-indigo-50/70 text-indigo-950 space-y-3 shadow-sm">
              <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-2 border-b border-indigo-200/60 pb-2.5">
                <div className="flex items-center gap-2">
                  <span className="text-xs font-bold uppercase tracking-wider text-indigo-900 flex items-center gap-1.5">
                    <CheckCircle2 className="w-4 h-4 text-indigo-700" />
                    <span>ClinVar Curated Clinical Significance</span>
                  </span>
                  <span className="text-[10px] px-2 py-0.5 rounded-full bg-indigo-200 text-indigo-900 font-bold uppercase">
                    Authoritative Ground Truth
                  </span>
                </div>
                <div className="flex items-center gap-2">
                  <span className="px-2.5 py-1 rounded-lg bg-indigo-600 text-white font-bold text-xs shadow-sm">
                    {variant.clinvar_clnsig}
                  </span>
                  {variant.clinvar_stars !== undefined && variant.clinvar_stars !== null && (
                    <span className="text-amber-500 font-bold text-sm tracking-widest bg-white px-2 py-0.5 rounded-lg border border-indigo-200 shadow-sm">
                      {"★".repeat(variant.clinvar_stars)}{"☆".repeat(Math.max(0, 4 - variant.clinvar_stars))}
                    </span>
                  )}
                </div>
              </div>

              <div className="grid grid-cols-1 sm:grid-cols-2 gap-2 text-xs">
                {variant.clinvar_review_status && (
                  <div>
                    <span className="text-slate-500 font-medium">Review Status: </span>
                    <span className="font-semibold text-slate-800">{variant.clinvar_review_status.replace(/_/g, " ")}</span>
                  </div>
                )}
                {variant.clinvar_variation_id && (
                  <div>
                    <span className="text-slate-500 font-medium">ClinVar Variation ID: </span>
                    <span className="font-mono font-semibold text-slate-800">{variant.clinvar_variation_id}</span>
                  </div>
                )}
                {variant.clinvar_disease_names && (
                  <div className="sm:col-span-2">
                    <span className="text-slate-500 font-medium">Reported Disease / Condition: </span>
                    <span className="font-semibold text-slate-800">{variant.clinvar_disease_names}</span>
                  </div>
                )}
              </div>

              <p className="text-[11px] text-indigo-800 leading-relaxed pt-2 border-t border-indigo-200/60">
                <strong>Biological & Clinical Integrity:</strong> In-silico model prioritization score ({variant.prioritization_score.toFixed(4)}) is a mathematical gradient-boosted ranking feature and does NOT modify, override, or replace this authoritative ClinVar curation.
              </p>
            </div>
          )}

          {/* Prioritization Score Callout */}
          <div
            className={`p-5 rounded-2xl border flex flex-col sm:flex-row items-start sm:items-center justify-between gap-4 ${
              isHighPriority
                ? "bg-amber-50/70 border-amber-200 text-amber-950"
                : "bg-sky-50/70 border-sky-200 text-sky-950"
            }`}
          >
            <div className="space-y-1">
              <div className="text-xs font-bold uppercase tracking-wider flex items-center gap-1.5">
                <BarChart3 className="w-4 h-4" />
                <span>Model Prioritization Score</span>
              </div>
              <div className="text-3xl font-extrabold tracking-tight">
                {variant.prioritization_score.toFixed(4)}
              </div>
              <p className="text-xs opacity-90 max-w-md">
                {isHighPriority
                  ? "High Model Priority (Score >= 0.50). XGBoost tree ensemble identified candidate features matching prioritization training criteria. Note: In silico ranking score, not a calibrated clinical diagnostic probability."
                  : "Lower Model Priority (Score < 0.50). Candidate features favor lower relative prioritization. Note: In silico ranking score, not a calibrated clinical diagnostic probability."}
              </p>
            </div>

            <button
              onClick={() => {
                onClose();
                onOpenEvidence(variant.variant_id_norm);
              }}
              className="inline-flex items-center gap-2 px-4 py-2.5 rounded-xl bg-slate-900 text-white text-xs font-semibold hover:bg-slate-800 transition shadow-sm shrink-0"
            >
              <BookOpen className="w-4 h-4" />
              <span>Explore RAG Evidence</span>
              <ArrowUpRight className="w-4 h-4" />
            </button>
          </div>

          {/* Section: SHAP Feature Attributions */}
          <div className="space-y-3">
            <div className="space-y-1">
              <div className="flex items-center justify-between flex-wrap gap-2">
                <h3 className="text-sm font-bold text-slate-900 flex items-center gap-2">
                  <span>Top SHAP Feature Attributions (Local Explainability)</span>
                </h3>
                <span className="text-[11px] text-slate-600 font-mono font-medium bg-slate-100 px-2 py-0.5 rounded border border-slate-200">
                  TreeExplainer Log-Odds
                </span>
              </div>
              <p className="text-xs text-slate-500 leading-relaxed">
                SHAP values reflect model decision-tree log-odds contributions under game theory. They illustrate mathematical feature importance in the XGBoost ensemble, NOT direct biological causality or disease mechanism.
              </p>
            </div>

            <div className="space-y-2.5">
              {variant.top_shap_features && variant.top_shap_features.length > 0 ? (
                variant.top_shap_features.map((feat, idx) => {
                  const isPositive = feat.shap_log_odds > 0;
                  return (
                    <div
                      key={idx}
                      className="p-3.5 rounded-xl border border-slate-100 bg-slate-50/50 hover:bg-slate-50 transition space-y-1.5"
                    >
                      <div className="flex items-center justify-between">
                        <div className="flex items-center gap-2">
                          {isPositive ? (
                            <TrendingUp className="w-4 h-4 text-rose-600 shrink-0" />
                          ) : (
                            <TrendingDown className="w-4 h-4 text-emerald-600 shrink-0" />
                          )}
                          <span className="font-mono font-semibold text-xs text-slate-800">
                            {feat.feature}
                          </span>
                          {feat.feature_value !== null && feat.feature_value !== undefined && (
                            <span className="text-[11px] px-1.5 py-0.5 rounded bg-slate-200/60 text-slate-600 font-mono">
                              val={feat.feature_value}
                            </span>
                          )}
                        </div>
                        <span
                          className={`font-mono font-bold text-xs ${
                            isPositive ? "text-rose-600" : "text-emerald-600"
                          }`}
                        >
                          {feat.shap_log_odds > 0 ? `+${feat.shap_log_odds.toFixed(3)}` : feat.shap_log_odds.toFixed(3)}
                        </span>
                      </div>
                      <p className="text-xs text-slate-600 leading-relaxed pl-6">
                        {feat.interpretation}
                      </p>
                    </div>
                  );
                })
              ) : (
                <div className="p-4 text-xs text-slate-400 italic text-center">
                  No SHAP features generated for this variant.
                </div>
              )}
            </div>
          </div>

          {/* Section: Grounded AI Interpretation (LLM Synthesis) */}
          {runId && (
            <ExplanationPanel
              runId={runId}
              variantId={variant.variant_id_norm}
              geneSymbol={variant.gene_symbol}
              prioritizationScore={variant.prioritization_score}
            />
          )}

          {/* Section: Raw Feature Vector */}
          <div className="rounded-2xl border border-slate-200 bg-white p-5 shadow-sm space-y-3">
            <div className="flex flex-col sm:flex-row sm:items-center justify-between border-b border-slate-100 pb-2.5 gap-2">
              <div>
                <h3 className="text-sm font-bold text-slate-900 flex items-center gap-2">
                  <Dna className="w-4 h-4 text-indigo-600" />
                  <span>Raw Input Features (14 Validated Genomic Attributes)</span>
                </h3>
                <p className="text-xs text-slate-500">
                  Authoritative annotation sources and biological applicability states (zero fabrication prevented).
                </p>
              </div>
              <div className="flex flex-wrap items-center gap-1.5 text-[10px] font-medium">
                <span className="inline-flex items-center gap-1 px-1.5 py-0.5 rounded bg-emerald-50 text-emerald-700 border border-emerald-200">
                  <span className="w-1.5 h-1.5 rounded-full bg-emerald-500"></span> Available
                </span>
                <span className="inline-flex items-center gap-1 px-1.5 py-0.5 rounded bg-indigo-50 text-indigo-700 border border-indigo-200">
                  <span className="w-1.5 h-1.5 rounded-full bg-indigo-500"></span> Not applicable
                </span>
                <span className="inline-flex items-center gap-1 px-1.5 py-0.5 rounded bg-amber-50 text-amber-700 border border-amber-200">
                  <span className="w-1.5 h-1.5 rounded-full bg-amber-500"></span> Not found
                </span>
                <span className="inline-flex items-center gap-1 px-1.5 py-0.5 rounded bg-rose-50 text-rose-700 border border-rose-200">
                  <span className="w-1.5 h-1.5 rounded-full bg-rose-500"></span> Lookup failed
                </span>
                <span className="inline-flex items-center gap-1 px-1.5 py-0.5 rounded bg-slate-100 text-slate-700 border border-slate-200">
                  <span className="w-1.5 h-1.5 rounded-full bg-slate-400"></span> Not retrieved
                </span>
              </div>
            </div>

            <div className="overflow-hidden rounded-xl border border-slate-200">
              <table className="table-fixed w-full text-left text-xs">
                <thead className="bg-slate-50 text-slate-600 font-semibold border-b border-slate-200">
                  <tr>
                    <th className="py-2.5 px-3 w-4/12">Feature & Source</th>
                    <th className="py-2.5 px-3 w-3/12">Observed Value</th>
                    <th className="py-2.5 px-3 w-5/12">Imputation & Annotation Status</th>
                  </tr>
                </thead>
                <tbody className="divide-y divide-slate-100">
                  {Object.entries(variant.raw_features).map(([k, rawVal]) => {
                    const detail = variant.raw_feature_details?.[k] || variant.feature_details?.[k];
                    const isMissing = detail
                      ? detail.is_missing
                      : (rawVal === null || rawVal === undefined || (typeof rawVal === "number" && isNaN(rawVal)));

                    return (
                      <tr key={k} className="hover:bg-slate-50/60 transition">
                        <td className="py-2.5 px-3">
                          <span className="font-mono font-semibold text-slate-900 block break-words">
                            {k}
                          </span>
                          <span className="text-[10px] text-slate-500 font-sans block mt-0.5 break-words">
                            Source: <span className="font-medium text-slate-700">{detail ? detail.source : "Genomic Pipeline"}</span>
                            {detail?.source_assembly && !detail?.source.includes(detail.source_assembly) ? ` (${detail.source_assembly})` : ""}
                          </span>

                        </td>
                        <td className="py-2.5 px-3 break-all font-mono">
                          {detail ? (
                            detail.status === "available" ? (
                              <span className="text-slate-900 font-bold">
                                {typeof detail.value === "number"
                                  ? (Number.isInteger(detail.value) ? detail.value : detail.value.toFixed(4))
                                  : String(detail.value)}
                              </span>
                            ) : detail.status === "not_applicable" ? (
                              <span className="inline-flex items-center px-2 py-0.5 rounded text-indigo-700 bg-indigo-50 border border-indigo-200 text-[11px] font-sans font-medium">
                                Not applicable
                              </span>
                            ) : detail.status === "not_found" ? (
                              <span className="inline-flex items-center px-2 py-0.5 rounded text-amber-700 bg-amber-50 border border-amber-200 text-[11px] font-sans font-medium">
                                Not found
                              </span>
                            ) : detail.status === "lookup_failed" ? (
                              <span className="inline-flex items-center px-2 py-0.5 rounded text-rose-700 bg-rose-50 border border-rose-200 text-[11px] font-sans font-medium">
                                Lookup failed
                              </span>
                            ) : (
                              <span className="inline-flex items-center px-2 py-0.5 rounded text-slate-700 bg-slate-100 border border-slate-200 text-[11px] font-sans font-medium">
                                Not retrieved
                              </span>
                            )
                          ) : (
                            isMissing ? (
                              <span className="inline-flex items-center px-2 py-0.5 rounded text-amber-700 bg-amber-50 border border-amber-200 text-[11px] font-sans font-medium">
                                Unavailable / Not annotated
                              </span>
                            ) : typeof rawVal === "number" ? (
                              <span className="text-slate-900 font-bold">
                                {Number.isInteger(rawVal) ? rawVal : rawVal.toFixed(4)}
                              </span>
                            ) : (
                              <span className="text-slate-900 font-medium font-sans">
                                {String(rawVal)}
                              </span>
                            )
                          )}
                        </td>
                        <td className="py-2.5 px-3 text-[11px] font-sans break-words">
                          {detail ? (
                            <div className="space-y-0.5">
                              {detail.status === "available" && (
                                <span className="inline-flex items-center gap-1 text-emerald-700 font-medium">
                                  <CheckCircle2 className="w-3.5 h-3.5 text-emerald-600 shrink-0" />
                                  <span>{detail.status_label || "Available"}</span>
                                </span>
                              )}
                              {detail.status === "not_applicable" && (
                                <span className="inline-flex items-center gap-1 text-indigo-700 font-medium">
                                  <Info className="w-3.5 h-3.5 text-indigo-600 shrink-0" />
                                  <span>{detail.status_label || "Not applicable"}</span>
                                </span>
                              )}
                              {detail.status === "not_found" && (
                                <span className="inline-flex items-center gap-1 text-amber-700 font-medium">
                                  <AlertTriangle className="w-3.5 h-3.5 text-amber-600 shrink-0" />
                                  <span>{detail.status_label || "Not found"}</span>
                                </span>
                              )}
                              {detail.status === "lookup_failed" && (
                                <span className="inline-flex items-center gap-1 text-rose-700 font-medium">
                                  <AlertCircle className="w-3.5 h-3.5 text-rose-600 shrink-0" />
                                  <span>{detail.status_label || "Lookup failed"}</span>
                                </span>
                              )}
                              {detail.status === "not_retrieved" && (
                                <span className="inline-flex items-center gap-1 text-slate-600 font-medium">
                                  <HelpCircle className="w-3.5 h-3.5 text-slate-400 shrink-0" />
                                  <span>{detail.status_label || "Not retrieved"}</span>
                                </span>
                              )}
                              {detail.reason && (
                                <p className="text-[10px] text-slate-500 leading-snug">
                                  {detail.reason}
                                </p>
                              )}
                              {detail.is_missing && (
                                <p className="text-[10px] text-slate-400 italic">
                                  Preserved null (Unimputed)
                                </p>
                              )}
                            </div>
                          ) : (
                            isMissing ? (
                              <span className="text-slate-500 italic">
                                Preserved null (Unimputed)
                              </span>
                            ) : (
                              <span className="inline-flex items-center gap-1 text-emerald-700 font-medium">
                                <CheckCircle2 className="w-3.5 h-3.5 text-emerald-600 shrink-0" />
                                <span>Observed Annotation</span>
                              </span>
                            )
                          )}
                        </td>
                      </tr>
                    );
                  })}
                </tbody>
              </table>
            </div>
          </div>
        </div>

        {/* Footer */}
        <div className="p-4 border-t border-slate-100 bg-slate-50 flex flex-wrap items-center justify-between gap-4 text-xs text-slate-500">
          <div className="flex flex-wrap items-center gap-2">
            <span>Assembly: <strong className="text-slate-700 font-semibold">GRCh38</strong></span>
            <span className="text-slate-300">•</span>
            <span className="text-[11px] text-slate-500 italic">Research use only — in silico ranking score is not a calibrated probability of pathogenicity.</span>
          </div>
          <button
            onClick={onClose}
            className="px-4 py-2 rounded-xl bg-white border border-slate-300 font-semibold text-slate-700 hover:bg-slate-100 transition shadow-sm ml-auto"
          >
            Close
          </button>
        </div>

      </div>
    </div>
  );
}
