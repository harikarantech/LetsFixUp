import { IssueCategory, ReportStatus } from "../types";

export const CATEGORY_LABELS: Record<IssueCategory, string> = {
  road_infrastructure: "Road & Infrastructure",
  waste_sanitation: "Waste & Sanitation",
  water: "Water & Drainage",
  public_utilities: "Public Utilities",
  environment: "Environment",
  other: "Other (Human Review)",
};

export const STATUS_LABELS: Record<ReportStatus, string> = {
  submitted: "Submitted",
  under_review: "Under Review",
  rejected: "Rejected",
  assigned: "Assigned",
  in_progress: "In Progress",
  resolved: "Resolved",
  reopened: "Reopened",
};

export const STATUS_COLORS: Record<ReportStatus, string> = {
  submitted: "bg-slate-100 text-slate-800 border-slate-300",
  under_review: "bg-amber-50 text-amber-800 border-amber-300",
  rejected: "bg-rose-50 text-rose-800 border-rose-300",
  assigned: "bg-blue-50 text-blue-800 border-blue-300",
  in_progress: "bg-indigo-50 text-indigo-800 border-indigo-300",
  resolved: "bg-emerald-50 text-emerald-800 border-emerald-300",
  reopened: "bg-orange-50 text-orange-800 border-orange-300",
};

export const PRIORITY_COLORS: Record<string, string> = {
  critical: "bg-rose-600 text-white",
  high: "bg-orange-500 text-white",
  medium: "bg-amber-500 text-white",
  low: "bg-slate-500 text-white",
};

export function formatDateTime(iso: string): string {
  return new Date(iso).toLocaleString("en-IN", {
    dateStyle: "medium",
    timeStyle: "short",
  });
}
