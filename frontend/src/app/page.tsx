import Link from "next/link";
import {
  Dna,
  ArrowRight,
  ShieldCheck,
  BrainCircuit,
  Database,
  FileCheck2,
  Sparkles,
  GitBranch,
  BarChart3,
  Layers,
} from "lucide-react";

export default function HomePage() {
  return (
    <div className="flex flex-col gap-16 py-12 px-4 sm:px-6 lg:px-8 max-w-7xl mx-auto w-full">
      {/* Hero Section */}
      <div className="flex flex-col items-center text-center space-y-6 max-w-4xl mx-auto pt-6">
        <div className="inline-flex items-center gap-2 px-3 py-1.5 rounded-full bg-sky-50 border border-sky-200 text-sky-800 text-xs font-semibold shadow-sm">
          <Sparkles className="w-3.5 h-3.5 text-sky-600" />
          <span>Research Framework for Precision Genomics</span>
        </div>

        <h1 className="text-4xl sm:text-5xl lg:text-6xl font-extrabold tracking-tight text-slate-900 leading-[1.15]">
          Explainable AI & Grounded Evidence for{" "}
          <span className="text-transparent bg-clip-text bg-gradient-to-r from-sky-600 to-indigo-600">
            Genomic Variant Prioritization
          </span>
        </h1>

        <p className="text-lg sm:text-xl text-slate-600 max-w-2xl leading-relaxed">
          GeneCopilot AI combines gradient-boosted ML trained on curated ClinVar datasets with
          mathematically exact TreeExplainer SHAP attributions and retrieval-augmented synthesis
          from ClinGen and PubMed.
        </p>

        <div className="flex flex-wrap items-center justify-center gap-4 pt-2">
          <Link
            href="/upload"
            className="inline-flex items-center gap-2 px-6 py-3.5 rounded-xl bg-gradient-to-r from-sky-600 to-indigo-600 text-white font-semibold text-sm shadow-lg shadow-sky-600/25 hover:shadow-sky-600/35 hover:scale-[1.02] active:scale-[0.98] transition-all"
          >
            <Dna className="w-4 h-4" />
            <span>Analyze Patient VCF</span>
            <ArrowRight className="w-4 h-4 ml-1" />
          </Link>
          <Link
            href="/dashboard"
            className="inline-flex items-center gap-2 px-6 py-3.5 rounded-xl bg-white border border-slate-300 text-slate-700 font-semibold text-sm hover:bg-slate-50 hover:border-slate-400 active:scale-[0.98] transition-all shadow-sm"
          >
            <BarChart3 className="w-4 h-4 text-slate-500" />
            <span>View Analysis Dashboard</span>
          </Link>
        </div>
      </div>

      {/* 4 Pillars of Scientific Integrity */}
      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-6">
        <div className="p-6 rounded-2xl bg-white border border-slate-200/80 shadow-sm hover:shadow-md transition-shadow space-y-3">
          <div className="w-10 h-10 rounded-xl bg-sky-50 text-sky-600 flex items-center justify-center">
            <ShieldCheck className="w-5 h-5" />
          </div>
          <h3 className="font-bold text-slate-900 text-base">Strict GRCh38 Validation</h3>
          <p className="text-xs text-slate-600 leading-relaxed">
            Automatic header validation strictly rejects GRCh37/hg19 genomes. Multiallelic sites are
            cleanly decomposed and non-canonical reference nucleotides are checked.
          </p>
        </div>

        <div className="p-6 rounded-2xl bg-white border border-slate-200/80 shadow-sm hover:shadow-md transition-shadow space-y-3">
          <div className="w-10 h-10 rounded-xl bg-indigo-50 text-indigo-600 flex items-center justify-center">
            <BrainCircuit className="w-5 h-5" />
          </div>
          <h3 className="font-bold text-slate-900 text-base">Gene-Heldout ML</h3>
          <p className="text-xs text-slate-600 leading-relaxed">
            Gradient-boosted decision trees evaluated under strict gene-held-out cross-validation
            to prevent gene-level data leakage and guarantee genuine generalization.
          </p>
        </div>

        <div className="p-6 rounded-2xl bg-white border border-slate-200/80 shadow-sm hover:shadow-md transition-shadow space-y-3">
          <div className="w-10 h-10 rounded-xl bg-amber-50 text-amber-600 flex items-center justify-center">
            <GitBranch className="w-5 h-5" />
          </div>
          <h3 className="font-bold text-slate-900 text-base">TreeExplainer SHAP</h3>
          <p className="text-xs text-slate-600 leading-relaxed">
            Exact mathematical feature attributions explaining every individual variant prediction.
            Log-odds contributions sum precisely to the final model score with zero error.
          </p>
        </div>

        <div className="p-6 rounded-2xl bg-white border border-slate-200/80 shadow-sm hover:shadow-md transition-shadow space-y-3">
          <div className="w-10 h-10 rounded-xl bg-emerald-50 text-emerald-600 flex items-center justify-center">
            <Database className="w-5 h-5" />
          </div>
          <h3 className="font-bold text-slate-900 text-base">Two-Tier RAG Architecture</h3>
          <p className="text-xs text-slate-600 leading-relaxed">
            Separates gene-level disease validity (ClinGen) from variant-level assertions
            (ClinVar review stars and PubMed citations) without synthetic hallucination.
          </p>
        </div>
      </div>

      {/* Visual Workflow Steps */}
      <div className="bg-gradient-to-b from-slate-900 to-slate-950 text-white rounded-3xl p-8 sm:p-12 shadow-xl space-y-8">
        <div className="text-center max-w-2xl mx-auto space-y-3">
          <div className="text-xs font-semibold uppercase tracking-wider text-sky-400">
            End-to-End Computational Workflow
          </div>
          <h2 className="text-2xl sm:text-3xl font-extrabold tracking-tight">
            From Raw VCF to Grounded Prioritization
          </h2>
          <p className="text-sm text-slate-400">
            Four disciplined computational stages engineered for transparency and reproducible research.
          </p>
        </div>

        <div className="grid grid-cols-1 md:grid-cols-4 gap-6 pt-4">
          <div className="relative p-5 rounded-xl bg-white/5 border border-white/10 space-y-3">
            <div className="text-xs font-bold text-sky-400">STAGE 1</div>
            <div className="font-bold text-slate-100 text-base flex items-center gap-2">
              <FileCheck2 className="w-4 h-4 text-sky-400" />
              <span>VCF Ingestion</span>
            </div>
            <p className="text-xs text-slate-300 leading-relaxed">
              Enforces GRCh38 assembly, splits multiallelic alleles into atomic rows, and normalizes chromosome nomenclature.
            </p>
          </div>

          <div className="relative p-5 rounded-xl bg-white/5 border border-white/10 space-y-3">
            <div className="text-xs font-bold text-indigo-400">STAGE 2</div>
            <div className="font-bold text-slate-100 text-base flex items-center gap-2">
              <Layers className="w-4 h-4 text-indigo-400" />
              <span>Feature Synthesis</span>
            </div>
            <p className="text-xs text-slate-300 leading-relaxed">
              Calculates 14 genomic features: sequence morphology, GC content, transition/transversion, ClinGen validity, and preserved null VEP/gnomAD annotations.
            </p>
          </div>

          <div className="relative p-5 rounded-xl bg-white/5 border border-white/10 space-y-3">
            <div className="text-xs font-bold text-amber-400">STAGE 3</div>
            <div className="font-bold text-slate-100 text-base flex items-center gap-2">
              <BrainCircuit className="w-4 h-4 text-amber-400" />
              <span>XGBoost & SHAP</span>
            </div>
            <p className="text-xs text-slate-300 leading-relaxed">
              Generates Model Prioritization Score (0.0–1.0) and decomposes local log-odds into directional SHAP feature contributions.
            </p>
          </div>

          <div className="relative p-5 rounded-xl bg-white/5 border border-white/10 space-y-3">
            <div className="text-xs font-bold text-emerald-400">STAGE 4</div>
            <div className="font-bold text-slate-100 text-base flex items-center gap-2">
              <Database className="w-4 h-4 text-emerald-400" />
              <span>RAG Synthesis</span>
            </div>
            <p className="text-xs text-slate-300 leading-relaxed">
              Retrieves ClinGen gene classifications, ClinVar review stars, and authentic PubMed citations with direct links.
            </p>
          </div>
        </div>
      </div>
    </div>
  );
}
