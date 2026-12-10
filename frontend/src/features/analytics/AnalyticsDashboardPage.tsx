import React from "react";
import { useQuery } from "@tanstack/react-query";
import { Download, AlertOctagon } from "lucide-react";
import { analyticsApi, BACKEND_ROOT } from "../../services/api";
import { useAuthStore } from "../../store/useAuthStore";
import { AnalyticsCharts } from "../../components/charts/AnalyticsCharts";
import { IssueMap } from "../../components/maps/IssueMap";
import { Card } from "../../components/ui/Card";

export const AnalyticsDashboardPage: React.FC = () => {
  const token = useAuthStore((s) => s.accessToken);

  const { data: overview } = useQuery({
    queryKey: ["analytics-overview"],
    queryFn: analyticsApi.overview,
  });

  const { data: hotspots = [] } = useQuery({
    queryKey: ["analytics-hotspots"],
    queryFn: analyticsApi.hotspots,
  });

  const handleExportCsv = async () => {
    const res = await fetch(`${BACKEND_ROOT}/api/v1/analytics/export.csv`, {
      headers: { Authorization: `Bearer ${token}` },
    });
    const blob = await res.blob();
    const url = URL.createObjectURL(blob);
    const a = document.createElement("a");
    a.href = url;
    a.download = "letsfixup_reports_export.csv";
    a.click();
  };

  const anomalies = hotspots.filter((h) => h.is_anomaly);

  return (
    <div className="space-y-6">
      <div className="flex flex-wrap items-center justify-between gap-3">
        <div>
          <h1 className="text-2xl font-bold text-slate-900">Civic Intelligence & Hotspot Analytics</h1>
          <p className="text-sm text-slate-600">
            Spatial grid clustering, recurring issue detection, and service-level metrics.
          </p>
        </div>
        <button
          type="button"
          onClick={handleExportCsv}
          className="inline-flex items-center gap-2 px-4 py-2 rounded-lg bg-slate-900 text-white text-xs font-semibold"
        >
          <Download className="w-4 h-4" /> Export CSV
        </button>
      </div>

      {anomalies.length > 0 && (
        <Card className="p-4 bg-rose-50 border-rose-200 space-y-2">
          <div className="flex items-center gap-2 text-rose-900 font-bold text-sm">
            <AlertOctagon className="w-5 h-5" />
            Spatial Surge Alerts ({anomalies.length}) — Analyst Verification Recommended
          </div>
          <p className="text-xs text-rose-800">
            Statistical anomaly alerts highlight unusual report density relative to historical cell baselines
            and do not constitute automated proof of an environmental incident.
          </p>
        </Card>
      )}

      {overview && <AnalyticsCharts data={overview} />}

      <Card className="p-5 space-y-3">
        <h3 className="text-sm font-semibold text-slate-900">Geographic Hotspot & Anomaly Map</h3>
        <IssueMap hotspots={hotspots} heightClass="h-80" />
      </Card>
    </div>
  );
};
