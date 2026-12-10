import React, { useState } from "react";
import { useParams } from "react-router-dom";
import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";
import { analyticsApi, BACKEND_ROOT, reportsApi } from "../../services/api";
import { ReportStatus } from "../../types";
import { CATEGORY_LABELS } from "../../utils/formatters";
import { PriorityBadge, StatusBadge } from "../../components/ui/Badge";
import { Card } from "../../components/ui/Card";
import { IssueMap } from "../../components/maps/IssueMap";
import { AIPredictionPanel } from "../../components/reports/AIPredictionPanel";
import { StatusTimeline } from "../../components/reports/StatusTimeline";

export const AuthorityCaseDetailPage: React.FC = () => {
  const { id = "" } = useParams();
  const qc = useQueryClient();
  const [nextStatus, setNextStatus] = useState<ReportStatus>("under_review");
  const [statusNote, setStatusNote] = useState("");
  const [deptId, setDeptId] = useState("");
  const [evidenceKey, setEvidenceKey] = useState("resolution/verified-repair-photo.jpg");
  const [evidenceNote, setEvidenceNote] = useState("");
  const [feedback, setFeedback] = useState<string | null>(null);

  const { data: report } = useQuery({
    queryKey: ["report", id],
    queryFn: () => reportsApi.getById(id),
    enabled: Boolean(id),
  });

  const { data: aiData } = useQuery({
    queryKey: ["report-ai", id],
    queryFn: () => reportsApi.getAI(id),
    enabled: Boolean(id),
  });

  const { data: duplicates = [] } = useQuery({
    queryKey: ["report-duplicates", id],
    queryFn: () => reportsApi.getDuplicates(id),
    enabled: Boolean(id),
  });

  const { data: orgs = [] } = useQuery({
    queryKey: ["organizations"],
    queryFn: analyticsApi.organizations,
  });

  const statusMut = useMutation({
    mutationFn: () => reportsApi.updateStatus(id, nextStatus, statusNote),
    onSuccess: () => {
      setStatusNote("");
      setFeedback("Status transition recorded in audit log.");
      qc.invalidateQueries({ queryKey: ["report", id] });
    },
    onError: (err: any) => setFeedback(err.response?.data?.error?.message || "Invalid transition."),
  });

  const assignMut = useMutation({
    mutationFn: () => reportsApi.assign(id, deptId, "Assigned via Authority Case Console"),
    onSuccess: () => {
      setFeedback("Case assigned to department.");
      qc.invalidateQueries({ queryKey: ["report", id] });
    },
  });

  const dupMut = useMutation({
    mutationFn: ({ candId, decision }: { candId: string; decision: "confirmed" | "rejected" }) =>
      reportsApi.reviewDuplicate(id, candId, decision),
    onSuccess: () => qc.invalidateQueries({ queryKey: ["report-duplicates", id] }),
  });

  const evidenceMut = useMutation({
    mutationFn: () => reportsApi.addResolutionEvidence(id, evidenceKey, evidenceNote),
    onSuccess: () => {
      setFeedback("Resolution evidence attached.");
      qc.invalidateQueries({ queryKey: ["report", id] });
    },
  });

  if (!report) return <p className="text-sm text-slate-500">Loading case...</p>;

  const departments = orgs.flatMap((o: any) => o.departments || []);

  return (
    <div className="space-y-6">
      {feedback && (
        <div className="p-3 rounded-lg bg-blue-50 border border-blue-200 text-xs font-medium text-blue-900">
          {feedback}
        </div>
      )}

      <Card className="p-6 space-y-4">
        <div className="flex flex-wrap items-center justify-between gap-2">
          <span className="text-xs font-bold uppercase text-civic-700">
            {CATEGORY_LABELS[report.category]}
          </span>
          <div className="flex items-center gap-2">
            <PriorityBadge level={report.priority_level} score={report.priority_score} />
            <StatusBadge status={report.status} />
          </div>
        </div>
        <h1 className="text-xl font-bold text-slate-900">{report.title}</h1>
        <p className="text-sm text-slate-700">{report.description}</p>
        <p className="text-xs text-slate-500">
          Exact Coordinates (Authorized View): {report.latitude}, {report.longitude}
        </p>

        {report.media.length > 0 && (
          <div className="grid grid-cols-1 sm:grid-cols-2 gap-3">
            {report.media.map((m) => (
              <img
                key={m.id}
                src={`${BACKEND_ROOT}${m.signed_url}`}
                alt="Evidence"
                className="rounded-lg border max-h-56 object-cover w-full"
              />
            ))}
          </div>
        )}

        <IssueMap center={[report.latitude, report.longitude]} zoom={16} reports={[report]} heightClass="h-52" />
      </Card>

      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
        <Card className="p-5 space-y-3">
          <h3 className="font-semibold text-slate-900 text-sm">Workflow Transition</h3>
          <select
            value={nextStatus}
            onChange={(e) => setNextStatus(e.target.value as ReportStatus)}
            className="w-full rounded-lg border border-slate-300 px-3 py-2 text-xs bg-white"
          >
            <option value="under_review">Under Review</option>
            <option value="assigned">Assigned</option>
            <option value="in_progress">In Progress</option>
            <option value="resolved">Resolved</option>
            <option value="rejected">Rejected</option>
            <option value="reopened">Reopened</option>
          </select>
          <input
            type="text"
            placeholder="Mandatory audit note (min 3 chars)..."
            value={statusNote}
            onChange={(e) => setStatusNote(e.target.value)}
            className="w-full rounded-lg border border-slate-300 px-3 py-2 text-xs"
          />
          <button
            type="button"
            onClick={() => statusMut.mutate()}
            disabled={statusNote.length < 3}
            className="px-4 py-2 rounded-lg bg-civic-700 text-white text-xs font-semibold disabled:opacity-50"
          >
            Apply Status Transition
          </button>
        </Card>

        <Card className="p-5 space-y-3">
          <h3 className="font-semibold text-slate-900 text-sm">Department Assignment</h3>
          <select
            value={deptId}
            onChange={(e) => setDeptId(e.target.value)}
            className="w-full rounded-lg border border-slate-300 px-3 py-2 text-xs bg-white"
          >
            <option value="">Select department...</option>
            {departments.map((d: any) => (
              <option key={d.id} value={d.id}>
                {d.name}
              </option>
            ))}
          </select>
          <button
            type="button"
            onClick={() => assignMut.mutate()}
            disabled={!deptId}
            className="px-4 py-2 rounded-lg bg-slate-900 text-white text-xs font-semibold disabled:opacity-50"
          >
            Assign Department
          </button>

          <div className="pt-3 border-t border-slate-200 space-y-2">
            <h4 className="font-semibold text-slate-900 text-xs">Submit Resolution Evidence</h4>
            <input
              type="text"
              value={evidenceKey}
              onChange={(e) => setEvidenceKey(e.target.value)}
              className="w-full rounded-lg border border-slate-300 px-2.5 py-1.5 text-xs"
            />
            <input
              type="text"
              placeholder="Field completion notes..."
              value={evidenceNote}
              onChange={(e) => setEvidenceNote(e.target.value)}
              className="w-full rounded-lg border border-slate-300 px-2.5 py-1.5 text-xs"
            />
            <button
              type="button"
              onClick={() => evidenceMut.mutate()}
              className="px-3 py-1.5 rounded-lg bg-emerald-700 text-white text-xs font-semibold"
            >
              Record Resolution Proof
            </button>
          </div>
        </Card>
      </div>

      <AIPredictionPanel
        aiData={aiData}
        duplicates={duplicates}
        canReviewDuplicates={true}
        onReviewDuplicate={(candId, decision) => dupMut.mutate({ candId, decision })}
      />

      <Card className="p-5 space-y-3">
        <h3 className="font-semibold text-slate-900 text-sm">Append-Only Status Ledger</h3>
        <StatusTimeline events={report.status_events} />
      </Card>
    </div>
  );
};
