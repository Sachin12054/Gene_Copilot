"use client";

import { AlertTriangle, CheckCircle2, HelpCircle } from "lucide-react";

interface ConflictBadgeProps {
  severity?: "NONE" | "LOW" | "MODERATE" | "HIGH" | string;
  hasConflict?: boolean;
  conflictType?: string;
}

export default function ConflictBadge({
  severity = "NONE",
  hasConflict = false,
  conflictType = "CONSENSUS_REACHED",
}: ConflictBadgeProps) {
  if (severity === "HIGH") {
    return (
      <span className="inline-flex items-center gap-1 px-2 py-0.5 rounded-full text-[10px] font-bold bg-rose-50 text-rose-700 border border-rose-200">
        <AlertTriangle className="w-3 h-3 text-rose-600" />
        <span>Major Discordance</span>
      </span>
    );
  }

  if (severity === "MODERATE" || hasConflict) {
    return (
      <span className="inline-flex items-center gap-1 px-2 py-0.5 rounded-full text-[10px] font-bold bg-amber-50 text-amber-700 border border-amber-200">
        <AlertTriangle className="w-3 h-3 text-amber-600" />
        <span>VUS Discordance</span>
      </span>
    );
  }

  if (conflictType === "NOT_DETERMINED") {
    return (
      <span className="inline-flex items-center gap-1 px-2 py-0.5 rounded-full text-[10px] font-medium bg-slate-50 text-slate-500 border border-slate-200">
        <HelpCircle className="w-3 h-3 text-slate-400" />
        <span>Uncurated</span>
      </span>
    );
  }

  return (
    <span className="inline-flex items-center gap-1 px-2 py-0.5 rounded-full text-[10px] font-medium bg-emerald-50 text-emerald-700 border border-emerald-200">
      <CheckCircle2 className="w-3 h-3 text-emerald-600" />
      <span>Concordant</span>
    </span>
  );
}
