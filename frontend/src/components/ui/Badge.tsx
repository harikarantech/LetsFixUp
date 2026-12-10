import React from "react";
import { ReportStatus } from "../../types";
import { PRIORITY_COLORS, STATUS_COLORS, STATUS_LABELS } from "../../utils/formatters";

export const StatusBadge: React.FC<{ status: ReportStatus }> = ({ status }) => (
  <span
    className={`inline-flex items-center px-2.5 py-0.5 rounded-full text-xs font-medium border ${STATUS_COLORS[status]}`}
  >
    {STATUS_LABELS[status]}
  </span>
);

export const PriorityBadge: React.FC<{ level: string; score?: number }> = ({ level, score }) => (
  <span
    className={`inline-flex items-center gap-1 px-2 py-0.5 rounded text-xs font-semibold uppercase tracking-wide ${
      PRIORITY_COLORS[level] || "bg-slate-500 text-white"
    }`}
  >
    {level}
    {typeof score === "number" ? ` (${Math.round(score)})` : ""}
  </span>
);
