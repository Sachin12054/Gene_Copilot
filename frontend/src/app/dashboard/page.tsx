"use client";

import { useEffect, useState } from "react";
import Link from "next/link";
import {
  Activity,
  ArrowRight,
  BarChart3,
  CheckCircle2,
  Clock,
  Dna,
  FileCode2,
  FileText,
  Plus,
  RefreshCw,
  Search,
  SlidersHorizontal,
  XCircle,
} from "lucide-react";
import { api } from "@/lib/api";
import { DashboardMetrics, AnalysisSummary } from "@/types";

export default function DashboardPage() {
  const [data, setData] = useState<DashboardMetrics | null>(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);
  const [searchTerm, setSearchTerm] = useState("");

  const loadData = async () => {
    try {
      setLoading(true);
      setError(null);
      const metrics = await api.getDashboard();
      setData(metrics);
    } catch (err: any) {
      setError(err.message || "Failed to load dashboard metrics");
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    loadData();
  }, []);

  const filteredRuns =
    data?.recent_runs.filter(
      (r) =>
        r.run_id.toLowerCase().includes(searchTerm.toLowerCase()) ||
        r.filename.toLowerCase().includes(searchTerm.toLowerCase())
    ) || [];

  return (
    <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-8 w-full space-y-8">
      {/* Page Header */}
      <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-4">
        <div>
          <h1 className="text-2xl sm:text-3xl font-extrabold text-slate-900 tracking-tight">
            Analysis Dashboard
          </h1>
          <p className="text-sm text-slate-500 mt-1">
            Monitor genomic inference jobs, track model prioritized cohorts, and inspect run histories.
          </p>
        </div>
        <div className="flex items-center gap-3">
          <button
            onClick={loadData}
            disabled={loading}
            className="inline-flex items-center gap-2 px-3.5 py-2 rounded-xl border border-slate-300 bg-white text-slate-700 text-sm font-medium hover:bg-slate-50 active:scale-[0.98] transition shadow-sm disabled:opacity-50"
          >
            <RefreshCw className={`w-4 h-4 ${loading ? "animate-spin text-sky-600" : ""}`} />
            <span>Refresh</span>
          </button>
          <Link
            href="/upload"
            className="inline-flex items-center gap-2 px-4 py-2 rounded-xl bg-sky-600 text-white text-sm font-semibold hover:bg-sky-700 shadow-md shadow-sky-600/20 active:scale-[0.98] transition"
          >
            <Plus className="w-4 h-4" />
            <span>New Analysis</span>
          </Link>
        </div>
      </div>

      {/* Metrics Cards */}
      <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-5">
        <div className="bg-white p-5 rounded-2xl border border-slate-200/80 shadow-sm space-y-2">
          <div className="flex items-center justify-between text-slate-500 text-xs font-semibold uppercase tracking-wider">
            <span>Total Analyses</span>
            <Activity className="w-4 h-4 text-sky-600" />
          </div>
          <div className="text-3xl font-extrabold text-slate-900">
            {loading ? "-" : data?.total_analyses ?? 0}
          </div>
          <p className="text-xs text-slate-500">Submitted genomic VCF datasets</p>
        </div>

        <div className="bg-white p-5 rounded-2xl border border-slate-200/80 shadow-sm space-y-2">
          <div className="flex items-center justify-between text-slate-500 text-xs font-semibold uppercase tracking-wider">
            <span>Completed Runs</span>
            <CheckCircle2 className="w-4 h-4 text-emerald-600" />
          </div>
          <div className="text-3xl font-extrabold text-emerald-600">
            {loading ? "-" : data?.completed_analyses ?? 0}
          </div>
          <p className="text-xs text-slate-500">Successfully prioritized cohorts</p>
        </div>

        <div className="bg-white p-5 rounded-2xl border border-slate-200/80 shadow-sm space-y-2">
          <div className="flex items-center justify-between text-slate-500 text-xs font-semibold uppercase tracking-wider">
            <span>Variants Processed</span>
            <Dna className="w-4 h-4 text-indigo-600" />
          </div>
          <div className="text-3xl font-extrabold text-slate-900">
            {loading ? "-" : data?.total_variants_processed ?? 0}
          </div>
          <p className="text-xs text-slate-500">Decomposed and feature-scored</p>
        </div>

        <div className="bg-white p-5 rounded-2xl border border-slate-200/80 shadow-sm space-y-2">
          <div className="flex items-center justify-between text-slate-500 text-xs font-semibold uppercase tracking-wider">
            <span>Prioritized Candidates</span>
            <BarChart3 className="w-4 h-4 text-amber-600" />
          </div>
          <div className="text-3xl font-extrabold text-amber-600">
            {loading ? "-" : data?.total_high_priority_candidates ?? 0}
          </div>
          <p className="text-xs text-slate-500">Model score &ge; 0.50 (High Model Priority)</p>
        </div>
      </div>

      {/* Analysis Runs Section */}
      <div className="bg-white rounded-2xl border border-slate-200/80 shadow-sm overflow-hidden">
        <div className="p-5 border-b border-slate-100 flex flex-col sm:flex-row sm:items-center justify-between gap-4">
          <div>
            <h2 className="font-bold text-slate-900 text-lg">Analysis Runs</h2>
            <p className="text-xs text-slate-500">Historical logs of all submitted genomic VCF evaluations</p>
          </div>
          <div className="relative w-full sm:w-64">
            <Search className="w-4 h-4 text-slate-400 absolute left-3 top-1/2 -translate-y-1/2" />
            <input
              type="text"
              placeholder="Search run ID or filename..."
              value={searchTerm}
              onChange={(e) => setSearchTerm(e.target.value)}
              className="w-full pl-9 pr-3 py-1.5 text-xs rounded-xl border border-slate-200 focus:outline-none focus:ring-2 focus:ring-sky-500"
            />
          </div>
        </div>

        {error && (
          <div className="p-6 text-sm text-rose-600 bg-rose-50 border-b border-rose-100">
            {error}
          </div>
        )}

        {/* Table or Empty State */}
        {loading ? (
          <div className="p-12 text-center text-slate-400 flex flex-col items-center gap-3">
            <RefreshCw className="w-6 h-6 animate-spin text-sky-600" />
            <span className="text-sm">Loading historical analysis runs...</span>
          </div>
        ) : filteredRuns.length === 0 ? (
          <div className="p-12 text-center space-y-4">
            <div className="w-12 h-12 rounded-2xl bg-sky-50 text-sky-600 mx-auto flex items-center justify-center">
              <FileCode2 className="w-6 h-6" />
            </div>
            <div className="space-y-1">
              <h3 className="font-semibold text-slate-800">No analysis runs found</h3>
              <p className="text-xs text-slate-500 max-w-sm mx-auto">
                {searchTerm
                  ? "No runs match your search query."
                  : "Submit your first patient VCF to run inference with XGBoost and retrieve grounded evidence."}
              </p>
            </div>
            {!searchTerm && (
              <Link
                href="/upload"
                className="inline-flex items-center gap-2 px-4 py-2 rounded-xl bg-sky-600 text-white text-xs font-semibold hover:bg-sky-700 transition"
              >
                <Plus className="w-4 h-4" />
                <span>Upload First VCF</span>
              </Link>
            )}
          </div>
        ) : (
          <div className="overflow-x-auto">
            <table className="w-full text-left text-xs">
              <thead className="bg-slate-50 text-slate-600 font-semibold uppercase tracking-wider border-b border-slate-200">
                <tr>
                  <th className="py-3 px-4">Status</th>
                  <th className="py-3 px-4">Run ID</th>
                  <th className="py-3 px-4">Source File</th>
                  <th className="py-3 px-4">Variants</th>
                  <th className="py-3 px-4">Prioritized</th>
                  <th className="py-3 px-4">Submitted</th>
                  <th className="py-3 px-4 text-right">Actions</th>
                </tr>
              </thead>
              <tbody className="divide-y divide-slate-100">
                {filteredRuns.map((run) => {
                  return (
                    <tr key={run.run_id} className="hover:bg-slate-50/60 transition">
                      <td className="py-3 px-4">
                        {run.status === "completed" && (
                          <span className="inline-flex items-center gap-1 px-2.5 py-0.5 rounded-full font-medium text-[11px] bg-emerald-50 text-emerald-700 border border-emerald-200">
                            <CheckCircle2 className="w-3 h-3" /> Completed
                          </span>
                        )}
                        {run.status === "processing" && (
                          <span className="inline-flex items-center gap-1 px-2.5 py-0.5 rounded-full font-medium text-[11px] bg-sky-50 text-sky-700 border border-sky-200">
                            <RefreshCw className="w-3 h-3 animate-spin" /> Processing
                          </span>
                        )}
                        {run.status === "pending" && (
                          <span className="inline-flex items-center gap-1 px-2.5 py-0.5 rounded-full font-medium text-[11px] bg-amber-50 text-amber-700 border border-amber-200">
                            <Clock className="w-3 h-3" /> Queued
                          </span>
                        )}
                        {run.status === "failed" && (
                          <span className="inline-flex items-center gap-1 px-2.5 py-0.5 rounded-full font-medium text-[11px] bg-rose-50 text-rose-700 border border-rose-200">
                            <XCircle className="w-3 h-3" /> Failed
                          </span>
                        )}
                      </td>
                      <td className="py-3 px-4 font-mono font-semibold text-slate-800">
                        {run.run_id}
                      </td>
                      <td className="py-3 px-4 text-slate-700 truncate max-w-[200px]" title={run.filename}>
                        {run.filename}
                      </td>
                      <td className="py-3 px-4 font-medium text-slate-900">
                        {run.total_variants}
                      </td>
                      <td className="py-3 px-4">
                        <span className="font-semibold text-amber-700">
                          {run.prioritized_count}
                        </span>
                      </td>
                      <td className="py-3 px-4 text-slate-500 whitespace-nowrap">
                        {new Date(run.created_at).toLocaleString()}
                      </td>
                      <td className="py-3 px-4 text-right">
                        {run.status === "completed" ? (
                          <Link
                            href={`/analyses/${run.run_id}`}
                            className="inline-flex items-center gap-1 px-3 py-1.5 rounded-lg bg-sky-50 text-sky-700 hover:bg-sky-100 font-semibold text-xs transition"
                          >
                            <span>Inspect</span>
                            <ArrowRight className="w-3 h-3" />
                          </Link>
                        ) : run.status === "failed" ? (
                          <span className="text-rose-500 text-xs italic" title={run.error_message || "Execution error"}>
                            Inspect error
                          </span>
                        ) : (
                          <span className="text-slate-400 text-xs italic">In progress...</span>
                        )}
                      </td>
                    </tr>
                  );
                })}
              </tbody>
            </table>
          </div>
        )}
      </div>
    </div>
  );
}
