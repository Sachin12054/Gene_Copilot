"use client";

import { useState, useEffect } from "react";
import {
  Sparkles,
  BookOpen,
  CheckCircle2,
  AlertTriangle,
  RefreshCw,
  ExternalLink,
  ShieldAlert,
  BrainCircuit,
  Fingerprint,
  Cpu,
  Layers,
  Clock,
} from "lucide-react";
import { api } from "@/lib/api";
import { ExplanationResponse, LlmStatusResponse } from "@/types";

interface ExplanationPanelProps {
  runId: string;
  variantId: string;
  geneSymbol: string;
  prioritizationScore: number;
}

export default function ExplanationPanel({
  runId,
  variantId,
  geneSymbol,
  prioritizationScore,
}: ExplanationPanelProps) {
  const [explanation, setExplanation] = useState<ExplanationResponse | null>(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [llmStatus, setLlmStatus] = useState<LlmStatusResponse | null>(null);
  const [switchingModel, setSwitchingModel] = useState(false);
  const [probingModel, setProbingModel] = useState(false);
  const [synthesisDuration, setSynthesisDuration] = useState<number | null>(null);

  const fetchStatus = async () => {
    try {
      const status = await api.getLlmStatus();
      setLlmStatus(status);
    } catch (err: any) {
      setLlmStatus({
        provider: "Ollama",
        is_connected: false,
        is_available: false,
        selected_model: "unknown",
        installed_models: [],
        status: "disconnected",
        error_message: err.message || "Failed to reach Ollama daemon.",
      });
    }
  };

  useEffect(() => {
    fetchStatus();
  }, []);

  const handleModelChange = async (newModel: string) => {
    if (!newModel || switchingModel) return;
    try {
      setSwitchingModel(true);
      setError(null);
      const res = await api.selectLlmModel(newModel);
      setLlmStatus(res);
    } catch (err: any) {
      setError(`Failed to switch to model ${newModel}: ${err.message}`);
    } finally {
      setSwitchingModel(false);
    }
  };

  const handleProbeModel = async () => {
    try {
      setProbingModel(true);
      setError(null);
      const res = await api.probeLlm();
      setLlmStatus(res);
    } catch (err: any) {
      setError(`Generation probe failed: ${err.message}`);
    } finally {
      setProbingModel(false);
    }
  };

  const handleGenerate = async () => {
    const startTime = performance.now();
    try {
      setLoading(true);
      setError(null);
      const res = await api.getVariantExplanation(runId, variantId);
      const dur = Math.round((performance.now() - startTime) / 100) / 10;
      setSynthesisDuration(dur);
      setExplanation(res);
      // Refresh LLM status so the status indicator transitions to Ready with timestamp and latency
      await fetchStatus();
    } catch (err: any) {
      setError(err.message || "Failed to generate LLM explanation via Ollama.");
      await fetchStatus();
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="rounded-2xl border border-indigo-100 bg-gradient-to-b from-indigo-50/40 to-white p-6 space-y-5">
      {/* Header */}
      <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-4 pb-1">
        <div className="flex items-start sm:items-center gap-3">
          <div className="w-10 h-10 rounded-xl bg-indigo-600 text-white flex items-center justify-center shadow-sm shrink-0">
            <Sparkles className="w-5 h-5" />
          </div>
          <div className="space-y-1">
            <div className="flex items-center gap-2 flex-wrap">
              <h3 className="font-bold text-base text-slate-900 tracking-tight">
                Grounded AI Interpretation
              </h3>
              <span className="text-[11px] px-2.5 py-0.5 rounded-full font-semibold bg-indigo-100 text-indigo-700 border border-indigo-200">
                RAG Synthesis
              </span>
            </div>
            <p className="text-xs text-slate-500">
              Local Ollama synthesis linking XGBoost ranking, SHAP drivers, and retrieved literature.
            </p>
          </div>
        </div>

        <button
          onClick={handleGenerate}
          disabled={loading || switchingModel || probingModel || (llmStatus !== null && !llmStatus.is_connected)}
          className="inline-flex items-center gap-2 px-4 py-2.5 rounded-xl bg-indigo-600 hover:bg-indigo-700 text-white text-xs font-semibold shadow-md shadow-indigo-600/20 active:scale-[0.98] transition disabled:opacity-50 shrink-0"
        >
          {loading ? (
            <>
              <RefreshCw className="w-4 h-4 animate-spin" />
              <span>Synthesizing ({llmStatus?.selected_model || "Ollama"})...</span>
            </>
          ) : (
            <>
              <BrainCircuit className="w-4 h-4" />
              <span>{explanation ? "Regenerate Interpretation" : "Generate AI Interpretation"}</span>
            </>
          )}
        </button>
      </div>

      {/* Ollama Status & Model Selector Bar */}
      <div className="flex flex-wrap items-center justify-between gap-3 p-3 rounded-xl bg-slate-50 border border-slate-200 text-xs">
        <div className="flex items-center gap-2 flex-wrap">
          <span className="font-bold text-slate-700 flex items-center gap-1.5">
            <Cpu className="w-3.5 h-3.5 text-indigo-600" />
            <span>LLM Backend:</span>
          </span>

          {llmStatus === null ? (
            <span className="text-slate-400">Probing local Ollama...</span>
          ) : llmStatus.status === "ready" || llmStatus.generation_ready ? (
            <span className="inline-flex items-center gap-1.5 px-2.5 py-0.5 rounded-full font-medium text-[11px] bg-emerald-50 text-emerald-800 border border-emerald-200">
              <span className="w-2 h-2 rounded-full bg-emerald-500 animate-pulse" />
              <span>
                Ollama Ready — {llmStatus.selected_model}
                {llmStatus.probe_timestamp ? ` (Daemon Ping: ${llmStatus.probe_timestamp}` : ""}
                {llmStatus.probe_latency_ms != null
                  ? `${llmStatus.probe_timestamp ? ", " : " (Daemon Ping: "}${
                      llmStatus.probe_latency_ms >= 1000
                        ? `${(llmStatus.probe_latency_ms / 1000).toFixed(1)}s`
                        : `${Math.round(llmStatus.probe_latency_ms)}ms`
                    })`
                  : llmStatus.probe_timestamp
                  ? ")"
                  : ""}
              </span>
            </span>
          ) : llmStatus.status === "generation_failed" ? (
            <span className="inline-flex items-center gap-1.5 px-2.5 py-0.5 rounded-full font-medium text-[11px] bg-amber-50 text-amber-900 border border-amber-300">
              <span className="w-2 h-2 rounded-full bg-amber-500" />
              <span>Inference Probe Warning: {llmStatus.selected_model}</span>
            </span>
          ) : llmStatus.is_connected && llmStatus.is_available ? (
            <span className="inline-flex items-center gap-1.5 px-2.5 py-0.5 rounded-full font-medium text-[11px] bg-sky-50 text-sky-800 border border-sky-200">
              <span className="w-2 h-2 rounded-full bg-sky-500" />
              <span>Ollama Daemon Connected — {llmStatus.selected_model} (Unprobed)</span>
            </span>
          ) : llmStatus.is_connected && !llmStatus.is_available ? (
            <span className="inline-flex items-center gap-1.5 px-2.5 py-0.5 rounded-full font-medium text-[11px] bg-amber-50 text-amber-800 border border-amber-200">
              <span className="w-2 h-2 rounded-full bg-amber-500" />
              <span>Model Not Installed: {llmStatus.selected_model}</span>
            </span>
          ) : (
            <span className="inline-flex items-center gap-1.5 px-2.5 py-0.5 rounded-full font-medium text-[11px] bg-rose-50 text-rose-800 border border-rose-200">
              <span className="w-2 h-2 rounded-full bg-rose-500" />
              <span>Ollama Unavailable (Connection Refused)</span>
            </span>
          )}

          {/* Lightweight Probe Button */}
          {llmStatus?.is_connected && (
            <button
              onClick={handleProbeModel}
              disabled={probingModel || loading || switchingModel}
              title="Execute a lightweight ping to verify actual inference generation"
              className="inline-flex items-center gap-1 px-2 py-0.5 rounded-md bg-white border border-slate-300 hover:bg-slate-100 text-slate-700 text-[10px] font-semibold transition disabled:opacity-50"
            >
              <RefreshCw className={`w-3 h-3 ${probingModel ? "animate-spin" : ""}`} />
              <span>{probingModel ? "Probing..." : "Test Probe"}</span>
            </button>
          )}
        </div>

        {/* Dynamic Model Dropdown */}
        {llmStatus && llmStatus.installed_models && llmStatus.installed_models.length > 0 && (
          <div className="flex items-center gap-2">
            <label htmlFor="model-select" className="text-[11px] font-semibold text-slate-500">
              Select Model:
            </label>
            <select
              id="model-select"
              value={llmStatus.selected_model}
              onChange={(e) => handleModelChange(e.target.value)}
              disabled={switchingModel || loading || probingModel}
              className="text-xs bg-white border border-slate-300 rounded-lg px-2.5 py-1 text-slate-800 font-mono focus:outline-none focus:ring-1 focus:ring-indigo-500 cursor-pointer disabled:opacity-50"
            >
              {llmStatus.installed_models.map((m) => (
                <option key={m} value={m}>
                  {m}
                </option>
              ))}
            </select>
            {switchingModel && <RefreshCw className="w-3.5 h-3.5 animate-spin text-indigo-600" />}
          </div>
        )}
      </div>
      <p className="text-[11px] text-slate-500 px-1">
        * Note: Daemon ping latency reflects a lightweight keep-alive / test probe responsiveness check and is distinct from full explanation generation duration (which depends on prompt token length and model parameter size, typically 10–30s on local hardware).
      </p>

      {/* Error state with prominent Retry button and specific diagnostics */}
      {error && (
        <div className="p-4 rounded-xl bg-rose-50 border border-rose-200 text-xs text-rose-800 space-y-2">
          <div className="font-bold flex items-center justify-between">
            <div className="flex items-center gap-1.5">
              <AlertTriangle className="w-4 h-4 text-rose-600" />
              <span>Generation Failed</span>
            </div>
            <button
              onClick={handleGenerate}
              disabled={loading || (llmStatus !== null && !llmStatus.is_connected)}
              className="inline-flex items-center gap-1 px-3 py-1 rounded-lg bg-rose-600 hover:bg-rose-700 text-white font-semibold text-[11px] shadow-sm transition disabled:opacity-50"
            >
              <RefreshCw className="w-3 h-3" />
              <span>Retry Generation</span>
            </button>
          </div>
          <p className="leading-relaxed font-mono text-[11px] bg-white/70 p-2.5 rounded-lg border border-rose-100">
            {error}
          </p>
          {error.includes("timed out") && (
            <div className="p-2 rounded bg-amber-50 border border-amber-200 text-[11px] text-amber-900 space-y-1">
              <strong>Tip: Inference Timeout</strong>
              <p>Generation exceeded the timeout limit. Consider switching to a faster model (e.g. <code className="bg-amber-100 px-1 py-0.5 rounded font-mono">gemma-3-4b:latest</code>) using the dropdown above.</p>
            </div>
          )}
          {error.includes("empty response") && (
            <div className="p-2 rounded bg-amber-50 border border-amber-200 text-[11px] text-amber-900 space-y-1">
              <strong>Tip: Empty Response Detected</strong>
              <p>The model returned an empty completion. This typically occurs when context tokens exceed model limits. Select <code className="bg-amber-100 px-1 py-0.5 rounded font-mono">gemma-3-4b:latest</code> and click Retry.</p>
            </div>
          )}
          {error.includes("Failed to connect") && (
            <p className="text-[11px] text-rose-700">
              Tip: Ensure the Ollama daemon is running locally by executing <code className="bg-rose-100 px-1 py-0.5 rounded font-mono">ollama serve</code> in a terminal.
            </p>
          )}
        </div>
      )}

      {/* Loading Inference State */}
      {loading && (
        <div className="p-6 rounded-xl bg-indigo-50/70 border border-indigo-200 text-xs space-y-3 animate-in fade-in">
          <div className="flex items-start gap-3">
            <RefreshCw className="w-5 h-5 text-indigo-600 animate-spin shrink-0 mt-0.5" />
            <div className="space-y-1">
              <h4 className="font-bold text-slate-900 text-xs">
                Generating Grounded AI Interpretation via {llmStatus?.selected_model || "Local Model"}...
              </h4>
              <p className="text-slate-600 leading-relaxed text-[11px]">
                Inference is currently running on the local Ollama daemon. Local inference on 3B/4B parameter models typically requires 10–30 seconds on CPU/iGPU hardware.
              </p>
              <p className="text-indigo-700 font-medium text-[11px]">
                Service readiness confirms daemon connectivity; structured clinical reasoning and citation verification are actively processing.
              </p>
            </div>
          </div>
          <div className="w-full bg-indigo-200/60 rounded-full h-1.5 overflow-hidden">
            <div className="bg-indigo-600 h-1.5 rounded-full w-2/3 animate-pulse" />
          </div>
        </div>
      )}

      {/* Unloaded State */}
      {!explanation && !loading && !error && (
        <div className="p-8 border border-dashed border-indigo-200 rounded-xl text-center space-y-2 bg-white/60">
          <Fingerprint className="w-8 h-8 text-indigo-400 mx-auto" />
          <h4 className="text-xs font-bold text-slate-800">No AI interpretation generated yet</h4>
          <p className="text-xs text-slate-500 max-w-md mx-auto">
            Click &quot;Generate AI Interpretation&quot; to invoke the local Ollama LLM synthesis engine.
            The model synthesizes ClinGen gene validity, ClinVar classification, and verified literature into a structured clinical rationale.
          </p>
        </div>
      )}

      {/* Loaded Explanation */}
      {explanation && (
        <div className="space-y-5 animate-in fade-in duration-200">
          {/* Metadata bar & Citation Audit */}
          {/* Metadata bar & Citation Audit */}
          <div className="space-y-2">
            <div className="flex flex-wrap items-center justify-between gap-3 p-4 rounded-xl bg-white border border-indigo-100 text-xs shadow-sm">
              <div className="flex items-center gap-2.5 flex-wrap">
                <span className="inline-flex items-center gap-1.5 px-3 py-1 rounded-lg bg-indigo-50 text-indigo-800 font-mono text-[11px] font-semibold border border-indigo-200">
                  <BrainCircuit className="w-3.5 h-3.5 text-indigo-600" />
                  <span>Engine: {explanation.provider}</span>
                </span>
                {synthesisDuration != null && (
                  <span className="inline-flex items-center gap-1.5 px-3 py-1 rounded-lg bg-slate-100 text-slate-800 text-[11px] font-semibold border border-slate-200">
                    <Clock className="w-3.5 h-3.5 text-slate-500" />
                    <span>Synthesis Time: <strong className="text-slate-900">{synthesisDuration}s</strong></span>
                  </span>
                )}
                <span className="inline-flex items-center gap-1.5 px-3 py-1 rounded-lg bg-slate-100 text-slate-800 text-[11px] font-semibold border border-slate-200">
                  <span className="text-slate-500 font-normal">Conflict Status:</span>
                  <strong className="text-slate-900">{explanation.conflict_status}</strong>
                </span>
              </div>

              {/* Citation Audit Badge */}
              <div className="flex items-center gap-2">
                {explanation.citation_audit.has_hallucinations ? (
                  <span className="inline-flex items-center gap-1.5 px-3 py-1 rounded-full text-[11px] font-bold bg-rose-50 text-rose-700 border border-rose-200">
                    <AlertTriangle className="w-3.5 h-3.5 text-rose-600" />
                    <span>Citation-Identifier Audit: Flagged Unverified Identifiers</span>
                  </span>
                ) : (
                  <span className="inline-flex items-center gap-1.5 px-3 py-1 rounded-full text-[11px] font-bold bg-emerald-50 text-emerald-800 border border-emerald-200">
                    <CheckCircle2 className="w-3.5 h-3.5 text-emerald-600" />
                    <span>Citation-Identifier Validation: Verified in Bundle ({explanation.citation_audit.supported_pmids.length} PMIDs)</span>
                  </span>
                )}
              </div>
            </div>

            <p className="text-[11px] text-slate-500 px-1 italic">
              Note: Citation-identifier validation confirms that cited PMID and MONDO identifiers exist in the retrieved evidence bundle. Presence of an identifier in context does NOT equate to semantic claim support, clinical proof, or direct variant causality.
            </p>
          </div>

          {/* Supported Citations Direct Links */}
          {explanation.citation_audit.supported_pmids.length > 0 && (
            <div className="p-4 rounded-xl bg-slate-50 border border-slate-200 text-xs space-y-2">
              <div className="flex items-center justify-between">
                <span className="font-bold text-slate-700 text-[11px] uppercase tracking-wider">
                  Retrieved Context Citations (Citation-Identifier Verification Only):
                </span>
                <span className="text-[10px] text-slate-400">Context Identifier Presence Only</span>
              </div>
              <div className="flex flex-wrap gap-2 pt-0.5">
                {explanation.citation_audit.supported_pmids.map((pmid) => (
                  <a
                    key={pmid}
                    href={`https://pubmed.ncbi.nlm.nih.gov/${pmid}/`}
                    target="_blank"
                    rel="noopener noreferrer"
                    className="inline-flex items-center gap-1 px-2.5 py-1 rounded-md bg-white border border-slate-300 text-sky-700 hover:text-sky-900 font-mono font-semibold text-[11px] hover:border-sky-400 transition shadow-xs"
                  >
                    <span>PMID:{pmid}</span>
                    <ExternalLink className="w-3 h-3 text-slate-400" />
                  </a>
                ))}
                {explanation.citation_audit.supported_mondos.map((mondo) => (
                  <a
                    key={mondo}
                    href={`https://monarchinitiative.org/disease/MONDO:${mondo}`}
                    target="_blank"
                    rel="noopener noreferrer"
                    className="inline-flex items-center gap-1 px-2.5 py-1 rounded-md bg-white border border-slate-300 text-indigo-700 hover:text-indigo-900 font-mono font-semibold text-[11px] hover:border-indigo-400 transition shadow-xs"
                  >
                    <span>MONDO:{mondo}</span>
                    <ExternalLink className="w-3 h-3 text-slate-400" />
                  </a>
                ))}
              </div>
            </div>
          )}

          {/* Markdown Content */}
          <div className="p-6 rounded-2xl bg-white border border-slate-200/90 shadow-sm text-xs text-slate-800 leading-relaxed whitespace-pre-wrap font-sans space-y-3">
            {explanation.explanation_markdown}
          </div>

          {/* Research Disclaimer */}
          <div className="p-3.5 rounded-xl bg-amber-50/90 border border-amber-200 text-[11px] text-amber-900 flex items-start gap-2.5">
            <ShieldAlert className="w-4 h-4 text-amber-600 shrink-0 mt-0.5" />
            <p className="leading-relaxed">
              <strong>Academic Research Disclaimer:</strong> This interpretation is synthesized
              computationally by a research decision-support tool. It is not an ACMG/AMP clinical diagnostic assertion.
              The prioritization score is an in silico gradient-boosted decision tree ranking, not a clinical disease probability.
            </p>
          </div>
        </div>
      )}
    </div>
  );
}
