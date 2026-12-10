import React, { useState } from "react";
import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";
import { Trash2 } from "lucide-react";
import { analyticsApi } from "../../services/api";
import { Card } from "../../components/ui/Card";

export const AdminConsolePage: React.FC = () => {
  const qc = useQueryClient();
  const [purgeMsg, setPurgeMsg] = useState<string | null>(null);

  const { data: orgs = [] } = useQuery({
    queryKey: ["organizations"],
    queryFn: analyticsApi.organizations,
  });

  const { data: auditLogs = [] } = useQuery({
    queryKey: ["audit-logs"],
    queryFn: analyticsApi.auditLogs,
  });

  const purgeMut = useMutation({
    mutationFn: (days: number) => analyticsApi.purgeOldReports(days),
    onSuccess: (res: any) => {
      setPurgeMsg(`Purged ${res.deleted_count} resolved/rejected report(s).`);
      qc.invalidateQueries({ queryKey: ["audit-logs"] });
      qc.invalidateQueries({ queryKey: ["analytics-overview"] });
    },
  });

  return (
    <div className="space-y-6">
      <div>
        <h1 className="text-2xl font-bold text-slate-900">Admin & AI Governance Console</h1>
        <p className="text-sm text-slate-600">
          Organizations, service areas, AI model governance policies, and immutable audit trail.
        </p>
      </div>

      {purgeMsg && (
        <div className="p-3 rounded-lg bg-emerald-50 border border-emerald-200 text-xs font-medium text-emerald-900">
          {purgeMsg}
        </div>
      )}

      <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
        <Card className="p-5 space-y-3">
          <h3 className="font-semibold text-slate-900 text-sm">Registered Organizations & Departments</h3>
          {orgs.map((o: any) => (
            <div key={o.id} className="p-3 rounded-lg bg-slate-50 border text-xs space-y-1">
              <p className="font-bold text-slate-900">{o.name}</p>
              <p className="text-slate-600">
                Departments: {o.departments?.map((d: any) => d.name).join(", ") || "None"}
              </p>
              <p className="text-slate-500">
                Service Areas: {o.service_areas?.map((s: any) => s.name).join(", ") || "None"}
              </p>
            </div>
          ))}
        </Card>

        <Card className="p-5 space-y-3 text-xs">
          <h3 className="font-semibold text-slate-900 text-sm">AI Governance & Data Retention</h3>
          <ul className="list-disc pl-4 space-y-1.5 text-slate-600">
            <li>Image Classifier: <code>vision-baseline-v1.0</code> (Human review threshold &lt; 0.65)</li>
            <li>Multilingual NLP: <code>multilingual-en-ta-hi-v1.0</code> (English, Tamil, Hindi + code-mixed)</li>
            <li>Duplicate Grouping: Candidate generation only; mandatory human confirmation</li>
            <li>Privacy Guardrail: EXIF stripping enabled; public coordinates rounded to 3 decimals</li>
          </ul>
          <div className="pt-2 border-t border-slate-200 flex flex-wrap gap-2">
            <button
              type="button"
              disabled={purgeMut.isPending}
              onClick={() => {
                if (window.confirm("Purge all resolved and rejected reports and their media files?")) {
                  purgeMut.mutate(0);
                }
              }}
              className="inline-flex items-center gap-1.5 px-3 py-1.5 rounded-lg bg-rose-600 text-white font-semibold hover:bg-rose-700"
            >
              <Trash2 className="w-3.5 h-3.5" />
              {purgeMut.isPending ? "Purging..." : "Clear Resolved/Rejected Data"}
            </button>
          </div>
        </Card>
      </div>

      <Card className="p-5 space-y-3">
        <h3 className="font-semibold text-slate-900 text-sm">Recent Security & Workflow Audit Events</h3>
        <div className="overflow-x-auto">
          <table className="w-full text-left text-xs">
            <thead>
              <tr className="border-b text-slate-500">
                <th className="py-2">Action</th>
                <th className="py-2">Entity</th>
                <th className="py-2">Timestamp</th>
              </tr>
            </thead>
            <tbody>
              {auditLogs.slice(0, 20).map((log: any) => (
                <tr key={log.id} className="border-b border-slate-100">
                  <td className="py-2 font-mono font-semibold text-civic-700">{log.action}</td>
                  <td className="py-2 text-slate-600">
                    {log.entity_type} ({log.entity_id.slice(0, 8)}...)
                  </td>
                  <td className="py-2 text-slate-500">{new Date(log.created_at).toLocaleString()}</td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </Card>
    </div>
  );
};
