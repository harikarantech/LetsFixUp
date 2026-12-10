import React from "react";
import { Link } from "react-router-dom";
import { useQuery } from "@tanstack/react-query";
import { FilePlus2, Compass, CheckCircle } from "lucide-react";
import { reportsApi } from "../../services/api";
import { useAuthStore } from "../../store/useAuthStore";
import { ReportCard } from "../../components/reports/ReportCard";
import { ScopeDisclaimer } from "../../components/ui/ScopeDisclaimer";

export const CitizenHomePage: React.FC = () => {
  const user = useAuthStore((s) => s.user);
  const { data, isLoading } = useQuery({
    queryKey: ["my-reports-home"],
    queryFn: () => reportsApi.list({ mine_only: true, page: 1 }),
  });

  return (
    <div className="space-y-6">
      <div className="bg-civic-900 text-white rounded-2xl p-6 flex flex-col sm:flex-row sm:items-center justify-between gap-4">
        <div>
          <h1 className="text-xl sm:text-2xl font-bold">Welcome, {user?.full_name}</h1>
          <p className="text-sm text-blue-100 mt-1">
            Help keep your neighborhood safe, clean, and well-maintained.
          </p>
        </div>
        <div className="flex flex-wrap gap-3">
          <Link
            to="/citizen/report"
            className="inline-flex items-center gap-2 px-4 py-2.5 rounded-xl bg-white text-civic-900 font-semibold text-sm hover:bg-blue-50"
          >
            <FilePlus2 className="w-4 h-4" /> Report New Issue
          </Link>
          <Link
            to="/citizen/nearby"
            className="inline-flex items-center gap-2 px-4 py-2.5 rounded-xl bg-civic-700 text-white font-semibold text-sm border border-blue-400/30 hover:bg-civic-600"
          >
            <Compass className="w-4 h-4" /> Explore Nearby
          </Link>
        </div>
      </div>

      <ScopeDisclaimer />

      <div className="space-y-3">
        <div className="flex items-center justify-between">
          <h2 className="text-lg font-bold text-slate-900 flex items-center gap-2">
            <CheckCircle className="w-5 h-5 text-civic-600" /> Your Recent Reports
          </h2>
          <Link to="/citizen/my-reports" className="text-xs font-semibold text-civic-700 hover:underline">
            View all ({data?.total ?? 0})
          </Link>
        </div>

        {isLoading ? (
          <p className="text-sm text-slate-500">Loading your reports...</p>
        ) : data?.items.length ? (
          <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
            {data.items.slice(0, 4).map((rep) => (
              <ReportCard key={rep.id} report={rep} linkPrefix="/citizen/reports" />
            ))}
          </div>
        ) : (
          <div className="bg-white rounded-xl border border-slate-200 p-8 text-center text-sm text-slate-600">
            You have not submitted any reports yet. Tap <strong>Report New Issue</strong> to begin.
          </div>
        )}
      </div>
    </div>
  );
};
