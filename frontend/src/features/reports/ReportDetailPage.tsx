import React, { useState } from "react";
import { useNavigate, useParams } from "react-router-dom";
import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";
import { CheckCircle, RotateCcw, Trash2 } from "lucide-react";
import { BACKEND_ROOT, reportsApi } from "../../services/api";
import { useAuthStore } from "../../store/useAuthStore";
import { CATEGORY_LABELS, formatDateTime } from "../../utils/formatters";
import { PriorityBadge, StatusBadge } from "../../components/ui/Badge";
import { Card } from "../../components/ui/Card";
import { ScopeDisclaimer } from "../../components/ui/ScopeDisclaimer";
import { IssueMap } from "../../components/maps/IssueMap";
import { StatusTimeline } from "../../components/reports/StatusTimeline";
import { AIPredictionPanel } from "../../components/reports/AIPredictionPanel";

export const ReportDetailPage: React.FC = () => {
  const { id = "" } = useParams();
  const navigate = useNavigate();
  const queryClient = useQueryClient();
  const currentUser = useAuthStore((s) => s.user);
  const [disputeNote, setDisputeNote] = useState("");

  const { data: report, isLoading } = useQuery({
    queryKey: ["report", id],
    queryFn: () => reportsApi.getById(id),
    enabled: Boolean(id),
  });

  const { data: aiData } = useQuery({
    queryKey: ["report-ai", id],
    queryFn: () => reportsApi.getAI(id),
    enabled: Boolean(id),
  });

  const verifyMutation = useMutation({
    mutationFn: ({ outcome, note }: { outcome: "verified" | "disputed"; note?: string }) =>
      reportsApi.verifyResolution(id, outcome, note),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ["report", id] });
    },
  });

  const deleteMutation = useMutation({
    mutationFn: () => reportsApi.delete(id),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ["my-reports"] });
      queryClient.invalidateQueries({ queryKey: ["my-reports-home"] });
      navigate("/citizen/my-reports");
    },
  });

  if (isLoading || !report) {
    return <p className="text-sm text-slate-500">Loading report details...</p>;
  }

  const canDelete =
    currentUser?.id === report.reporter_id &&
    (report.status === "submitted" || report.status === "under_review");

  return (
    <div className="max-w-4xl mx-auto space-y-6">
      <Card className="p-6 space-y-4">
        <div className="flex flex-wrap items-center justify-between gap-2">
          <span className="text-xs font-bold uppercase tracking-wider text-civic-700">
            {CATEGORY_LABELS[report.category]}
          </span>
          <div className="flex flex-wrap items-center gap-2">
            <PriorityBadge level={report.priority_level} score={report.priority_score} />
            <StatusBadge status={report.status} />
            {canDelete && (
              <button
                type="button"
                disabled={deleteMutation.isPending}
                onClick={() => {
                  if (window.confirm("Delete this report permanently?")) {
                    deleteMutation.mutate();
                  }
                }}
                className="inline-flex items-center gap-1 px-3 py-1 rounded-lg bg-rose-50 text-rose-700 border border-rose-200 text-xs font-semibold hover:bg-rose-100"
              >
                <Trash2 className="w-3.5 h-3.5" />
                {deleteMutation.isPending ? "Deleting..." : "Delete Report"}
              </button>
            )}
          </div>
        </div>

        <h1 className="text-2xl font-bold text-slate-900">{report.title}</h1>
        <p className="text-sm text-slate-700 whitespace-pre-line">{report.description}</p>
        <p className="text-xs text-slate-500">
          Reported {formatDateTime(report.created_at)} •{" "}
          {report.address || `${report.latitude}, ${report.longitude}`}
        </p>

        {report.media.length > 0 && (
          <div className="grid grid-cols-1 sm:grid-cols-2 gap-3 pt-2">
            {report.media.map((m) => (
              <img
                key={m.id}
                src={`${BACKEND_ROOT}${m.signed_url}`}
                alt="Citizen submitted evidence"
                className="rounded-lg border border-slate-200 max-h-64 w-full object-cover"
              />
            ))}
          </div>
        )}

        <IssueMap
          center={[report.latitude, report.longitude]}
          zoom={15}
          reports={[report]}
          heightClass="h-56"
        />
      </Card>

      {report.status === "resolved" && (
        <Card className="p-5 bg-emerald-50/70 border-emerald-200 space-y-3">
          <h3 className="font-bold text-emerald-950">Resolution Verification</h3>
          <p className="text-xs text-emerald-800">
            Authorized staff marked this issue as resolved. Please confirm if the problem is fixed or
            reopen with feedback.
          </p>
          <div className="flex flex-wrap items-center gap-3">
            <button
              type="button"
              onClick={() => verifyMutation.mutate({ outcome: "verified", note: "Confirmed resolved by citizen." })}
              className="inline-flex items-center gap-1.5 px-4 py-2 rounded-lg bg-emerald-700 text-white text-xs font-semibold hover:bg-emerald-800"
            >
              <CheckCircle className="w-4 h-4" /> Confirm Resolution
            </button>
            <input
              type="text"
              placeholder="Reason if issue persists..."
              value={disputeNote}
              onChange={(e) => setDisputeNote(e.target.value)}
              className="rounded-lg border border-slate-300 px-3 py-1.5 text-xs bg-white"
            />
            <button
              type="button"
              onClick={() =>
                verifyMutation.mutate({
                  outcome: "disputed",
                  note: disputeNote || "Issue persists on site.",
                })
              }
              className="inline-flex items-center gap-1.5 px-4 py-2 rounded-lg bg-orange-600 text-white text-xs font-semibold hover:bg-orange-700"
            >
              <RotateCcw className="w-4 h-4" /> Dispute & Reopen
            </button>
          </div>
        </Card>
      )}

      <AIPredictionPanel aiData={aiData} />

      <Card className="p-5 space-y-4">
        <h3 className="font-semibold text-slate-900">Auditable Status History</h3>
        <StatusTimeline events={report.status_events} />
      </Card>

      <ScopeDisclaimer />
    </div>
  );
};
