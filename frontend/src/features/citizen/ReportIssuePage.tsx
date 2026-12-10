import React, { useState } from "react";
import { useNavigate } from "react-router-dom";
import { reportsApi } from "../../services/api";
import { useAuthStore } from "../../store/useAuthStore";
import { ReportForm, ReportFormValues } from "../../components/forms/ReportForm";
import { Card } from "../../components/ui/Card";
import { ScopeDisclaimer } from "../../components/ui/ScopeDisclaimer";

export const ReportIssuePage: React.FC = () => {
  const navigate = useNavigate();
  const { offlineDrafts, removeOfflineDraft } = useAuthStore();
  const [submitting, setSubmitting] = useState(false);
  const [error, setError] = useState<string | null>(null);

  const handleOnlineSubmit = async (values: ReportFormValues, photo: File | null) => {
    setSubmitting(true);
    setError(null);
    try {
      const idemKey = `report-${Date.now()}-${Math.random().toString(36).slice(2, 8)}`;
      const created = await reportsApi.create(values, idemKey);
      if (photo) {
        await reportsApi.uploadMedia(created.id, photo);
      }
      navigate(`/citizen/reports/${created.id}`);
    } catch (err: any) {
      setError(err.response?.data?.error?.message || "Failed to submit report.");
    } finally {
      setSubmitting(false);
    }
  };

  const syncDraft = async (draft: any) => {
    setSubmitting(true);
    try {
      const created = await reportsApi.create({
        category: draft.category,
        title: draft.title,
        description: draft.description,
        latitude: draft.latitude,
        longitude: draft.longitude,
        address: draft.address,
        consent_granted: true,
      });
      removeOfflineDraft(draft.id);
      navigate(`/citizen/reports/${created.id}`);
    } catch {
      setError("Could not sync offline draft yet.");
    } finally {
      setSubmitting(false);
    }
  };

  return (
    <div className="max-w-3xl mx-auto space-y-5">
      <div>
        <h1 className="text-2xl font-bold text-slate-900">Report a Public Issue</h1>
        <p className="text-sm text-slate-600 mt-1">
          Submit clear photo evidence and pin the location so civic teams can triage accurately.
        </p>
      </div>

      {offlineDrafts.length > 0 && (
        <Card className="p-4 bg-amber-50 border-amber-200 space-y-2">
          <h3 className="text-xs font-bold uppercase text-amber-900">
            Saved Offline Drafts ({offlineDrafts.length})
          </h3>
          {offlineDrafts.map((d) => (
            <div key={d.id} className="flex items-center justify-between text-xs bg-white p-2.5 rounded border">
              <span className="font-medium">{d.title}</span>
              <button
                type="button"
                onClick={() => syncDraft(d)}
                className="px-3 py-1 rounded bg-civic-700 text-white font-semibold"
              >
                Sync Now
              </button>
            </div>
          ))}
        </Card>
      )}

      {error && <div className="p-3 rounded-lg bg-rose-50 text-rose-700 text-sm">{error}</div>}

      <Card className="p-6">
        <ReportForm onSubmitOnline={handleOnlineSubmit} isSubmitting={submitting} />
      </Card>

      <ScopeDisclaimer />
    </div>
  );
};
