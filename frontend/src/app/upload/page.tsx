"use client";

import { useState, useRef } from "react";
import { useRouter } from "next/navigation";
import {
  Upload,
  FileCheck2,
  AlertTriangle,
  ShieldCheck,
  ShieldAlert,
  ArrowRight,
  RefreshCw,
  Dna,
  FileCode,
  CheckCircle,
} from "lucide-react";
import { api } from "@/lib/api";

export default function UploadPage() {
  const router = useRouter();
  const fileInputRef = useRef<HTMLInputElement>(null);

  const [selectedFile, setSelectedFile] = useState<File | null>(null);
  const [isDragging, setIsDragging] = useState(false);
  const [isSubmitting, setIsSubmitting] = useState(false);
  const [errorMessage, setErrorMessage] = useState<string | null>(null);
  const [successInfo, setSuccessInfo] = useState<{ runId: string } | null>(null);

  const handleDragOver = (e: React.DragEvent) => {
    e.preventDefault();
    setIsDragging(true);
  };

  const handleDragLeave = (e: React.DragEvent) => {
    e.preventDefault();
    setIsDragging(false);
  };

  const handleDrop = (e: React.DragEvent) => {
    e.preventDefault();
    setIsDragging(false);
    if (e.dataTransfer.files && e.dataTransfer.files.length > 0) {
      handleFileSelected(e.dataTransfer.files[0]);
    }
  };

  const handleFileChange = (e: React.ChangeEvent<HTMLInputElement>) => {
    if (e.target.files && e.target.files.length > 0) {
      handleFileSelected(e.target.files[0]);
    }
  };

  const handleFileSelected = (file: File) => {
    setErrorMessage(null);
    const fname = file.name.toLowerCase();
    if (!fname.endsWith(".vcf") && !fname.endsWith(".vcf.gz")) {
      setErrorMessage("Invalid file format. Please upload a standard .vcf or .vcf.gz file.");
      return;
    }
    const MAX_UPLOAD_SIZE = 200 * 1024 * 1024; // 200 MiB
    if (file.size > MAX_UPLOAD_SIZE) {
      setErrorMessage("File exceeds 200 MiB limit. Maximum upload size: 200 MiB.");
      return;
    }
    setSelectedFile(file);
  };

  const handleUpload = async () => {
    if (!selectedFile) return;

    try {
      setIsSubmitting(true);
      setErrorMessage(null);
      const res = await api.uploadVcf(selectedFile);
      setSuccessInfo({ runId: res.run_id });

      // Redirect immediately to analysis results page
      setTimeout(() => {
        router.push(`/analyses/${res.run_id}`);
      }, 1200);
    } catch (err: any) {
      setErrorMessage(err.message || "Failed to submit VCF for analysis.");
    } finally {
      setIsSubmitting(false);
    }
  };

  // Sample clinical panel for one-click testing
  const handleLoadSample = async () => {
    setErrorMessage(null);
    const sampleVcfContent = `##fileformat=VCFv4.2
##reference=GRCh38
##source=GeneCopilot_Sample_Clinical_Cohort
#CHROM\tPOS\tID\tREF\tALT\tQUAL\tFILTER\tINFO
chr17\t43093215\trs886040024\tTAC\tT\t100\tPASS\tGENE=BRCA1;CLNSIG=Pathogenic
chr20\t58888000\t.\tA\tG\t90\tPASS\tGENE=GNAS;CLNSIG=Uncertain_significance
chr11\t67425123\trs1234567\tC\tT\t95\tPASS\tGENE=PRCD;CLNSIG=Pathogenic
chr8\t98342111\trs998877\tG\tA\t99\tPASS\tGENE=GDAP1;CLNSIG=Benign
chr4\t12345678\trs112233\tT\tC\t85\tPASS\tGENE=FAT4;CLNSIG=Likely_benign
chr22\t39123456\trs554433\tC\tG\t92\tPASS\tGENE=ATF4;CLNSIG=Uncertain_significance
chr12\t123621783\t.\tT\tA,C\t95\tPASS\tGENE=EIF2B1
chr1\t155235812\trs76763715\tC\tT\t99\tPASS\tGENE=GBA1;CLNSIG=Pathogenic
chr7\t117559590\t.\tATCT\tA\t80\tPASS\tGENE=NOVEL_GENE
`;
    const blob = new Blob([sampleVcfContent], { type: "text/plain" });
    const sampleFile = new File([blob], "sample_patient_cohort_grch38.vcf", {
      type: "text/plain",
    });
    setSelectedFile(sampleFile);
  };

  return (
    <div className="max-w-4xl mx-auto px-4 sm:px-6 lg:px-8 py-10 w-full space-y-8">
      {/* Page Title */}
      <div className="text-center space-y-2">
        <h1 className="text-3xl font-extrabold text-slate-900 tracking-tight">
          Submit Genomic VCF
        </h1>
        <p className="text-sm text-slate-600 max-w-lg mx-auto">
          Upload a patient variant call format file aligned to GRCh38 for explainable ML prioritization and grounded RAG evidence retrieval.
        </p>
      </div>

      {/* Assembly & Privacy Advisory Cards */}
      <div className="grid grid-cols-1 sm:grid-cols-2 gap-4">
        <div className="p-4 rounded-xl border border-indigo-200 bg-indigo-50/70 flex items-start gap-3 text-xs text-indigo-900">
          <ShieldCheck className="w-5 h-5 text-indigo-600 shrink-0 mt-0.5" />
          <div className="space-y-1">
            <span className="font-bold">Strict GRCh38 Required</span>
            <p className="text-indigo-800/90 leading-relaxed">
              Coordinates must be aligned to the GRCh38/hg38 reference assembly. GRCh37/hg19 datasets will be automatically identified and rejected by the validator.
            </p>
          </div>
        </div>

        <div className="p-4 rounded-xl border border-amber-200 bg-amber-50/70 flex items-start gap-3 text-xs text-amber-900">
          <ShieldAlert className="w-5 h-5 text-amber-600 shrink-0 mt-0.5" />
          <div className="space-y-1">
            <span className="font-bold">PHI Privacy Notice</span>
            <p className="text-amber-800/90 leading-relaxed">
              Ensure files are stripped of Direct Patient Identifiers (PHI) prior to analysis. File sizes up to 200 MiB and cohorts up to 5,000 variants are supported.
            </p>
          </div>
        </div>
      </div>

      {/* Upload Box */}
      <div className="bg-white rounded-2xl border border-slate-200/90 shadow-sm p-8 space-y-6">
        <div
          onDragOver={handleDragOver}
          onDragLeave={handleDragLeave}
          onDrop={handleDrop}
          onClick={() => fileInputRef.current?.click()}
          className={`border-2 border-dashed rounded-2xl p-10 text-center cursor-pointer transition-all ${
            isDragging
              ? "border-sky-500 bg-sky-50/50 scale-[1.01]"
              : selectedFile
              ? "border-emerald-400 bg-emerald-50/30"
              : "border-slate-300 hover:border-sky-400 hover:bg-slate-50/60"
          }`}
        >
          <input
            ref={fileInputRef}
            type="file"
            accept=".vcf,.gz,.vcf.gz"
            onChange={handleFileChange}
            className="hidden"
          />

          <div className="flex flex-col items-center justify-center space-y-3">
            <div
              className={`w-14 h-14 rounded-2xl flex items-center justify-center ${
                selectedFile
                  ? "bg-emerald-100 text-emerald-600"
                  : "bg-sky-50 text-sky-600"
              }`}
            >
              {selectedFile ? (
                <FileCheck2 className="w-7 h-7" />
              ) : (
                <Upload className="w-7 h-7" />
              )}
            </div>

            {selectedFile ? (
              <div className="space-y-1">
                <span className="font-bold text-slate-800 text-base">
                  {selectedFile.name}
                </span>
                <p className="text-xs text-slate-500">
                  Size: {(selectedFile.size / 1024).toFixed(1)} KB — Click or drag to replace
                </p>
              </div>
            ) : (
              <div className="space-y-1">
                <span className="font-bold text-slate-800 text-sm">
                  Drag and drop your VCF file here, or click to browse
                </span>
                <p className="text-xs text-slate-500">
                  Supported: Standard .vcf and .vcf.gz files. Maximum upload size: 200 MiB.
                </p>
              </div>
            )}
          </div>
        </div>

        {/* Error message */}
        {errorMessage && (
          <div className="rounded-xl p-4 bg-rose-50 border border-rose-200 text-xs text-rose-700 flex items-start gap-3">
            <AlertTriangle className="w-4 h-4 text-rose-600 shrink-0 mt-0.5" />
            <div className="space-y-1">
              <span className="font-bold">Validation or Ingestion Error</span>
              <p>{errorMessage}</p>
            </div>
          </div>
        )}

        {/* Success Banner */}
        {successInfo && (
          <div className="rounded-xl p-4 bg-emerald-50 border border-emerald-200 text-xs text-emerald-800 flex items-center gap-3">
            <CheckCircle className="w-5 h-5 text-emerald-600 shrink-0" />
            <div>
              <span className="font-bold">Analysis Run Initialized ({successInfo.runId})!</span>
              <p>Redirecting to variant prioritization dashboard...</p>
            </div>
          </div>
        )}

        {/* Actions Bar */}
        <div className="flex flex-col sm:flex-row items-center justify-between gap-4 pt-2">
          <button
            type="button"
            onClick={handleLoadSample}
            disabled={isSubmitting}
            className="inline-flex items-center gap-2 text-xs font-semibold text-sky-600 hover:text-sky-700 bg-sky-50 px-3.5 py-2 rounded-xl border border-sky-200/80 hover:bg-sky-100 transition"
          >
            <FileCode className="w-4 h-4" />
            <span>Load Sample GRCh38 Clinical Panel (10 Variants)</span>
          </button>

          <button
            type="button"
            onClick={handleUpload}
            disabled={!selectedFile || isSubmitting}
            className="w-full sm:w-auto inline-flex items-center justify-center gap-2 px-6 py-3 rounded-xl bg-gradient-to-r from-sky-600 to-indigo-600 text-white font-semibold text-sm shadow-md shadow-sky-600/20 hover:shadow-lg disabled:opacity-50 disabled:cursor-not-allowed active:scale-[0.98] transition"
          >
            {isSubmitting ? (
              <>
                <RefreshCw className="w-4 h-4 animate-spin" />
                <span>Running Inference & RAG...</span>
              </>
            ) : (
              <>
                <Dna className="w-4 h-4" />
                <span>Execute Prioritization</span>
                <ArrowRight className="w-4 h-4 ml-1" />
              </>
            )}
          </button>
        </div>
      </div>
    </div>
  );
}
