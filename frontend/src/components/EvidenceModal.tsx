"use client";

import { useEffect, useState } from "react";
import { EvidenceResponse } from "@/types";
import { api } from "@/lib/api";
import {
  X,
  BookOpen,
  Database,
  FileText,
  ExternalLink,
  ShieldAlert,
  Star,
  CheckCircle2,
  AlertTriangle,
  RefreshCw,
  GitBranch,
  Layers,
  Sparkles,
} from "lucide-react";

interface EvidenceModalProps {
  runId: string;
  variantId: string | null;
  onClose: () => void;
}

function getSufficiencyBadge(status: string) {
  switch (status) {
    case "VARIANT_CURATED_WITH_LITERATURE":
      return { label: "Variant Curated + Lit", color: "bg-emerald-50 text-emerald-700 border-emerald-200" };
    case "VARIANT_CURATED_NO_LITERATURE":
      return { label: "Variant Curated (No Lit)", color: "bg-blue-50 text-blue-700 border-blue-200" };
    case "GENE_VALIDITY_ONLY":
      return { label: "Gene Validity Only", color: "bg-indigo-50 text-indigo-700 border-indigo-200" };
    case "CONFLICTING_ASSERTIONS_PRESENT":
      return { label: "Conflicting Assertions", color: "bg-amber-50 text-amber-700 border-amber-200" };
    case "UNANNOTATED_OR_NOVEL":
      return { label: "Unannotated / Novel", color: "bg-slate-100 text-slate-600 border-slate-200" };
    case "SUFFICIENT":
      return { label: "Sufficient Evidence", color: "bg-emerald-50 text-emerald-700 border-emerald-200" };
    case "PARTIAL":
      return { label: "Partial Evidence", color: "bg-amber-50 text-amber-700 border-amber-200" };
    default:
      return { label: (status || "Unknown").replace(/_/g, " "), color: "bg-slate-100 text-slate-600 border-slate-200" };
  }
}

function getTierBadge(tier?: string) {
  switch (tier) {
    case "direct_variant_evidence":
      return { label: "Direct Variant Evidence", color: "bg-emerald-50 text-emerald-800 border-emerald-200" };
    case "gene_level_evidence":
      return { label: "Gene-Level Evidence", color: "bg-sky-50 text-sky-800 border-sky-200" };
    case "related_biological_context":
      return { label: "Related Biological Context (Pathway)", color: "bg-purple-50 text-purple-800 border-purple-200" };
    case "relevance_not_established":
      return { label: "Preliminary / Context Not Established", color: "bg-slate-100 text-slate-700 border-slate-200" };
    default:
      return null;
  }
}

export default function EvidenceModal({
  runId,
  variantId,
  onClose,
}: EvidenceModalProps) {
  const [evidence, setEvidence] = useState<EvidenceResponse | null>(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    if (!variantId) return;

    let isMounted = true;
    setLoading(true);
    setError(null);

    api
      .getVariantEvidence(runId, variantId)
      .then((data) => {
        if (isMounted) setEvidence(data);
      })
      .catch((err: any) => {
        if (isMounted) setError(err.message || "Failed to retrieve evidence bundle.");
      })
      .finally(() => {
        if (isMounted) setLoading(false);
      });

    return () => {
      isMounted = false;
    };
  }, [runId, variantId]);

  if (!variantId) return null;

  return (
    <div className="fixed inset-0 z-50 flex items-center justify-center p-4 sm:p-6 bg-slate-900/60 backdrop-blur-sm overflow-y-auto animate-in fade-in duration-200">
      <div className="bg-white rounded-3xl border border-slate-200 shadow-2xl max-w-4xl w-full max-h-[90vh] flex flex-col overflow-hidden">
        {/* Header */}
        <div className="p-6 border-b border-slate-100 flex items-start justify-between gap-4 bg-slate-50/60">
          <div className="space-y-1">
            <div className="flex items-start sm:items-center gap-3">
              <span className="w-9 h-9 rounded-xl bg-indigo-50 text-indigo-600 flex items-center justify-center shrink-0 mt-0.5 sm:mt-0">
                <Database className="w-5 h-5" />
              </span>
              <div className="space-y-1">
                <div className="flex flex-col sm:flex-row sm:items-center gap-2">
                  <h2 className="font-bold text-lg text-slate-900 tracking-tight">
                    RAG Evidence Explorer
                  </h2>{" "}
                  {evidence && (
                    <span
                      className={`text-xs px-2.5 py-0.5 rounded-full font-semibold border w-fit inline-flex items-center gap-1 ${
                        getSufficiencyBadge(evidence.evidence_sufficiency).color
                      }`}
                    >
                      {getSufficiencyBadge(evidence.evidence_sufficiency).label}
                    </span>
                  )}
                </div>
                <p className="text-xs text-slate-500 font-mono">
                  Variant: <span className="text-slate-800 font-semibold">{variantId}</span>
                </p>
              </div>
            </div>
          </div>

          <button
            onClick={onClose}
            aria-label="Close modal"
            className="p-1.5 rounded-xl hover:bg-slate-200 text-slate-400 hover:text-slate-700 transition shrink-0"
          >
            <X className="w-5 h-5" />
          </button>
        </div>

        {/* Modal Body */}
        <div className="p-6 space-y-6 overflow-y-auto flex-1">
          {loading ? (
            <div className="p-16 text-center text-slate-400 flex flex-col items-center justify-center gap-3">
              <RefreshCw className="w-8 h-8 animate-spin text-sky-600" />
              <span className="text-sm font-medium">Retrieving ClinGen, ClinVar & PubMed evidence...</span>
            </div>
          ) : error ? (
            <div className="p-6 rounded-2xl bg-rose-50 border border-rose-200 text-rose-700 text-xs space-y-2">
              <div className="flex items-center gap-2 font-bold text-sm">
                <AlertTriangle className="w-4 h-4 text-rose-600" />
                <span>Evidence Retrieval Error</span>
              </div>
              <p>{error}</p>
            </div>
          ) : evidence ? (
            <>
              {/* Conflict banner if conflicting assertions exist */}
              {evidence.has_conflicting_assertions && (
                <div className="p-4 rounded-2xl bg-amber-50 border border-amber-200 text-xs text-amber-900 flex items-start gap-3">
                  <AlertTriangle className="w-5 h-5 text-amber-600 shrink-0 mt-0.5" />
                  <div className="space-y-1">
                    <span className="font-bold uppercase tracking-wider text-amber-800">
                      Conflicting Submissions Alert
                    </span>
                    <p className="leading-relaxed">
                      Independent submitters have logged conflicting clinical classifications for this variant in ClinVar.
                    </p>
                    {evidence.conflict_details.map((detail, idx) => (
                      <div key={idx} className="font-mono text-[11px] text-amber-800">
                        • {detail}
                      </div>
                    ))}
                  </div>
                </div>
              )}

              {/* Section 1: Gene-Level Evidence (ClinGen) */}
              <div className="rounded-2xl border border-indigo-200 bg-gradient-to-b from-indigo-50/40 via-white to-white p-5 shadow-sm space-y-4">
                <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-1 border-b border-indigo-100 pb-2">
                  <div className="flex items-center gap-2 text-xs font-bold text-indigo-950 uppercase tracking-wider">
                    <GitBranch className="w-4 h-4 text-indigo-600" />
                    <span>1. Gene-Level Clinical Validity (ClinGen Curation)</span>
                  </div>
                  <span className="text-[11px] text-indigo-700 bg-indigo-100/70 px-2 py-0.5 rounded font-medium">
                    Gene Disease Validity Prior
                  </span>
                </div>
                <p className="text-xs text-slate-500">
                  Curated by Clinical Genome Resource (ClinGen) Expert Panels. Reflects gene-disease validity, independent of physical variant consensus.
                </p>

                {evidence.gene_level_evidence.length > 0 ? (
                  <div className="grid grid-cols-1 gap-3">
                    {evidence.gene_level_evidence.map((item, idx) => (
                      <div
                        key={idx}
                        className="p-4 rounded-xl border border-indigo-100 bg-white space-y-2 hover:border-indigo-200 transition"
                      >
                        <div className="flex flex-wrap items-center justify-between gap-3">
                          <span className="font-bold text-sm text-indigo-950 break-words mr-3">
                            {item.disease_label}
                          </span>{" "}
                          <span className="px-2.5 py-0.5 rounded-full text-xs font-bold bg-indigo-100 text-indigo-800 border border-indigo-200 shrink-0">
                            {item.classification}
                          </span>
                        </div>
                        <div className="text-xs text-slate-600 grid grid-cols-1 sm:grid-cols-2 gap-2 pt-1 font-sans">
                          <div>
                            Inheritance: <strong className="text-slate-800">{item.mode_of_inheritance}</strong>
                          </div>
                          <div>
                            Curated by: <strong className="text-slate-800">{item.expert_panel}</strong>
                          </div>
                        </div>
                        <div className="pt-2 flex items-center gap-3 text-xs">
                          <a
                            href={item.report_url}
                            target="_blank"
                            rel="noopener noreferrer"
                            className="inline-flex items-center gap-1 text-indigo-600 hover:text-indigo-800 font-semibold underline"
                          >
                            <span>Official ClinGen Validity Report</span>
                            <ExternalLink className="w-3.5 h-3.5" />
                          </a>
                        </div>
                      </div>
                    ))}
                  </div>
                ) : (
                  <div className="p-4 rounded-xl border border-slate-200 bg-slate-50 text-xs text-slate-500">
                    No curated ClinGen assertions for gene <strong>{evidence.query.gene_symbol}</strong>. Absence of curation reflects lack of Expert Panel review, not lack of disease association.
                  </div>
                )}
              </div>

              {/* Section 2: Variant-Specific Evidence (ClinVar) */}
              <div className="rounded-2xl border border-amber-200 bg-gradient-to-b from-amber-50/40 via-white to-white p-5 shadow-sm space-y-4">
                <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-1 border-b border-amber-100 pb-2">
                  <div className="flex items-center gap-2 text-xs font-bold text-amber-950 uppercase tracking-wider">
                    <Star className="w-4 h-4 text-amber-500 fill-amber-500" />
                    <span>2. Variant-Specific Consensus (ClinVar Submissions)</span>
                  </div>
                  <span className="text-[11px] text-amber-800 bg-amber-100/70 px-2 py-0.5 rounded font-medium">
                    Variant Consensus & Star Ratings
                  </span>
                </div>
                <p className="text-xs text-slate-500">
                  Aggregated assertions from ClinVar submissions for this specific genomic coordinate.
                </p>

                {evidence.variant_specific_evidence.length > 0 ? (
                  <div className="grid grid-cols-1 gap-3">
                    {evidence.variant_specific_evidence.map((item, idx) => (
                      <div
                        key={idx}
                        className="p-4 rounded-xl border border-amber-100 bg-white space-y-2 hover:border-amber-200 transition"
                      >
                        <div className="flex flex-wrap items-center justify-between gap-2">
                          <div className="flex items-center gap-2">
                            <span className="font-bold text-sm text-slate-900">
                              {item.clinical_significance}
                            </span>
                            <div className="flex items-center">
                              {[...Array(4)].map((_, sIdx) => (
                                <Star
                                  key={sIdx}
                                  className={`w-3.5 h-3.5 ${
                                    sIdx < item.stars
                                      ? "text-amber-400 fill-amber-400"
                                      : "text-slate-200"
                                  }`}
                                />
                              ))}
                              <span className="ml-1 text-[11px] text-slate-500 font-medium">
                                ({item.stars}-star review)
                              </span>
                            </div>
                          </div>
                          <span className="text-xs px-2 py-0.5 rounded bg-slate-100 text-slate-700 font-medium">
                            {item.review_status}
                          </span>
                        </div>
                        <p className="text-xs text-slate-500">
                          Severity: <strong className="text-slate-700">{item.consequence_severity}</strong>
                        </p>
                        {(item.variation_id || item.allele_id) && (
                          <div className="flex flex-wrap items-center gap-2 py-1.5 px-2.5 rounded-lg bg-amber-50/60 border border-amber-200/80 text-[11px] text-amber-950 font-sans">
                            <span className="font-semibold text-amber-900">Confirmed Provenance:</span>
                            {item.variation_id && (
                              <span>Variation ID: <code className="font-mono font-bold text-slate-800">{item.variation_id}</code></span>
                            )}
                            {item.allele_id && (
                              <span>• Allele ID: <code className="font-mono font-bold text-slate-800">{item.allele_id}</code></span>
                            )}
                            {item.genome_assembly && (
                              <span>• Assembly: <code className="font-mono text-slate-800">{item.genome_assembly}</code></span>
                            )}
                            {item.variant_id_norm && (
                              <span>• Allele: <code className="font-mono text-slate-800">{item.variant_id_norm}</code></span>
                            )}
                          </div>
                        )}
                        <div className="pt-1">
                          <a
                            href={item.url}
                            target="_blank"
                            rel="noopener noreferrer"
                            className="inline-flex items-center gap-1 text-sky-600 hover:text-sky-800 text-xs font-semibold underline"
                          >
                            <span>View ClinVar Record</span>
                            <ExternalLink className="w-3.5 h-3.5" />
                          </a>
                        </div>
                      </div>
                    ))}
                  </div>
                ) : (
                  <div className="p-4 rounded-xl border border-slate-200 bg-slate-50 text-xs text-slate-500">
                    No matching ClinVar record in local candidate cache for variant {variantId}.
                  </div>
                )}
              </div>

              {/* Section 3: Literature Evidence (PubMed) */}
              <div className="rounded-2xl border border-emerald-200 bg-gradient-to-b from-emerald-50/40 via-white to-white p-5 shadow-sm space-y-4">
                <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-1 border-b border-emerald-100 pb-2">
                  <div className="flex items-center gap-2 text-xs font-bold text-emerald-950 uppercase tracking-wider">
                    <BookOpen className="w-4 h-4 text-emerald-600" />
                    <span>3. Peer-Reviewed Literature (PubMed E-Utilities & Local Index)</span>
                  </div>
                  <span className="text-[11px] text-emerald-800 bg-emerald-100/70 px-2 py-0.5 rounded font-medium">
                    4-Tier Relevance Framework
                  </span>
                </div>
                <p className="text-xs text-slate-500 leading-relaxed">
                  Published scientific literature categorized into direct variant evidence, gene-level findings, related pathway context, or preliminary citations.
                  Only direct variant evidence provides locus-specific support; gene-level and pathway partner papers provide biological context and must not be counted as proving variant-level pathogenicity.
                </p>

                {evidence.literature_evidence.length > 0 ? (
                  <div className="grid grid-cols-1 gap-3">
                    {evidence.literature_evidence.map((art, idx) => (
                      <div
                        key={idx}
                        className="p-4 rounded-xl border border-emerald-100 bg-white space-y-2 hover:border-emerald-200 transition"
                      >
                        <div className="flex items-start justify-between gap-3">
                          <h4 className="font-bold text-xs text-slate-900 leading-snug break-words">
                            {art.title}
                          </h4>
                          <div className="flex items-center gap-2 shrink-0 flex-wrap justify-end">
                            {getTierBadge(art.relevance_tier) && (
                              <span
                                className={`px-2 py-0.5 rounded text-[10px] font-semibold border mr-2 ${
                                  getTierBadge(art.relevance_tier)?.color
                                }`}
                              >
                                {getTierBadge(art.relevance_tier)?.label}
                              </span>
                            )}{" "}
                            <span className="px-2 py-0.5 rounded bg-emerald-100 text-emerald-800 text-[10px] font-mono font-bold">
                              PMID:{art.pmid}
                            </span>
                          </div>
                        </div>
                        <p className="text-[11px] text-slate-500">
                          {art.journal} {art.publication_year && `(${art.publication_year})`}
                        </p>
                        {art.relevance_rationale && (
                          <p className={`text-[11px] p-2 rounded-lg border leading-relaxed ${
                            art.relevance_tier === "related_biological_context"
                              ? "bg-purple-50/70 text-purple-900 border-purple-200"
                              : "bg-amber-50/60 text-slate-700 border-amber-100"
                          }`}>
                            <span className="font-semibold not-italic">
                              {art.relevance_tier === "related_biological_context" ? "Pathway Partner Context: " : "Relevance context: "}
                            </span>
                            {art.relevance_rationale}
                          </p>
                        )}
                        {art.abstract && (
                          <p className="text-xs text-slate-600 line-clamp-4 leading-relaxed bg-slate-50/60 p-2.5 rounded-xl border border-slate-100 break-words">
                            {art.abstract}
                          </p>
                        )}
                        <div className="pt-1">
                          <a
                            href={art.pubmed_url}
                            target="_blank"
                            rel="noopener noreferrer"
                            className="inline-flex items-center gap-1 text-emerald-700 hover:text-emerald-900 text-xs font-semibold underline"
                          >
                            <span>Open on PubMed (NCBI)</span>
                            <ExternalLink className="w-3.5 h-3.5" />
                          </a>
                        </div>
                      </div>
                    ))}
                  </div>
                ) : (
                  <div className="p-4 rounded-xl border border-slate-200 bg-slate-50 text-xs text-slate-500">
                    No verified PubMed citations found for query.
                  </div>
                )}
              </div>

              {/* Caveats Box */}
              {evidence.caveats && evidence.caveats.length > 0 && (
                <div className="p-4 rounded-2xl bg-slate-100/70 border border-slate-200 text-xs text-slate-600 space-y-1.5">
                  <div className="font-bold text-slate-800 flex items-center gap-1.5">
                    <ShieldAlert className="w-4 h-4 text-slate-600" />
                    <span>Scientific Caveats & Provenance:</span>
                  </div>
                  <ul className="list-disc pl-5 space-y-1 text-slate-600">
                    {evidence.caveats.map((c, idx) => (
                      <li key={idx}>{c}</li>
                    ))}
                  </ul>
                </div>
              )}
            </>
          ) : null}
        </div>

        {/* Footer */}
        <div className="p-4 border-t border-slate-100 bg-slate-50 flex flex-wrap items-center justify-between gap-4 text-xs text-slate-500">
          <span className="mr-3">Retrieval: <strong className="text-slate-700 font-semibold">ClinGen & PubMed E-utilities</strong></span>{" "}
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
