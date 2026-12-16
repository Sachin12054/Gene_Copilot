import { AlertTriangle, Dna, ExternalLink, ShieldAlert } from "lucide-react";

export default function Footer() {
  return (
    <footer className="w-full border-t border-slate-200 bg-white py-8 mt-auto">
      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 space-y-6">
        {/* Research Disclaimer Box */}
        <div className="rounded-xl border border-amber-200 bg-amber-50/70 p-4 text-xs text-amber-900 flex items-start gap-3">
          <ShieldAlert className="w-5 h-5 text-amber-600 shrink-0 mt-0.5" />
          <div className="space-y-1">
            <span className="font-semibold uppercase tracking-wider text-amber-800">
              Research & Investigational Use Notice:
            </span>
            <p className="text-amber-800/90 leading-relaxed">
              GeneCopilot AI is a computational decision-support and variant prioritization system engineered for genomic research.
              The <strong>Model Prioritization Score (0.0 – 1.0)</strong> is an in silico ranking indicator derived from gradient-boosted decision trees and SHAP game-theoretic attributions.
              It does <em>not</em> represent clinical diagnostic probability or proof of pathogenic causality. All clinical interpretations must be validated by board-certified medical geneticists in accordance with ACMG/AMP clinical practice guidelines.
            </p>
          </div>
        </div>

        {/* Bottom Credits & Links */}
        <div className="flex flex-col sm:flex-row items-center justify-between text-xs text-slate-500 gap-4">
          <div className="flex items-center gap-2">
            <Dna className="w-4 h-4 text-sky-600" />
            <span>GeneCopilot AI — DNA Sequencing Research Framework</span>
          </div>
          <div className="flex items-center gap-4">
            <span className="text-slate-400">Strict GRCh38 Genome Assembly</span>
            <span>•</span>
            <span className="text-slate-400">Ensembl VEP & ClinGen RAG</span>
            <span>•</span>
            <span className="text-slate-400">TreeExplainer SHAP</span>
          </div>
        </div>
      </div>
    </footer>
  );
}
