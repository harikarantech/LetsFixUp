import React, { useState } from "react";
import { useQuery } from "@tanstack/react-query";
import { reportsApi, analyticsApi } from "../../services/api";
import { ReportCard } from "../../components/reports/ReportCard";
import { IssueMap } from "../../components/maps/IssueMap";
import { Card } from "../../components/ui/Card";

export const AuthorityDashboardPage: React.FC = () => {
  const [statusFilter, setStatusFilter] = useState<string>("");
  const [categoryFilter, setCategoryFilter] = useState<string>("");

  const { data: reportsData, isLoading } = useQuery({
    queryKey: ["authority-reports", statusFilter, categoryFilter],
    queryFn: () =>
      reportsApi.list({
        status: statusFilter || undefined,
        category: categoryFilter || undefined,
      }),
  });

  const { data: overview } = useQuery({
    queryKey: ["analytics-overview-ops"],
    queryFn: analyticsApi.overview,
  });

  return (
    <div className="space-y-6">
      <div>
        <h1 className="text-2xl font-bold text-slate-900">Authority Operations & Case Queue</h1>
        <p className="text-sm text-slate-600">
          Prioritized civic reports with AI triage support, duplicate review, and auditable assignment.
        </p>
      </div>

      {overview && (
        <div className="grid grid-cols-2 lg:grid-cols-4 gap-4">
          <Card className="p-4">
            <p className="text-xs text-slate-500">Total Reports</p>
            <p className="text-2xl font-bold text-slate-900 mt-1">{overview.total_reports}</p>
          </Card>
          <Card className="p-4">
            <p className="text-xs text-slate-500">Open Backlog</p>
            <p className="text-2xl font-bold text-amber-600 mt-1">{overview.open_reports}</p>
          </Card>
          <Card className="p-4">
            <p className="text-xs text-slate-500">Resolved Cases</p>
            <p className="text-2xl font-bold text-emerald-600 mt-1">{overview.resolved_reports}</p>
          </Card>
          <Card className="p-4">
            <p className="text-xs text-slate-500">Avg Resolution Time</p>
            <p className="text-2xl font-bold text-civic-700 mt-1">{overview.avg_resolution_hours}h</p>
          </Card>
        </div>
      )}

      <IssueMap reports={reportsData?.items || []} heightClass="h-72" />

      <div className="flex flex-wrap items-center gap-3">
        <select
          value={statusFilter}
          onChange={(e) => setStatusFilter(e.target.value)}
          className="rounded-lg border border-slate-300 px-3 py-2 text-xs bg-white"
        >
          <option value="">All Statuses</option>
          <option value="submitted">Submitted</option>
          <option value="under_review">Under Review</option>
          <option value="assigned">Assigned</option>
          <option value="in_progress">In Progress</option>
          <option value="resolved">Resolved</option>
          <option value="reopened">Reopened</option>
        </select>

        <select
          value={categoryFilter}
          onChange={(e) => setCategoryFilter(e.target.value)}
          className="rounded-lg border border-slate-300 px-3 py-2 text-xs bg-white"
        >
          <option value="">All Categories</option>
          <option value="road_infrastructure">Road & Infrastructure</option>
          <option value="waste_sanitation">Waste & Sanitation</option>
          <option value="water">Water & Drainage</option>
          <option value="public_utilities">Public Utilities</option>
          <option value="environment">Environment</option>
          <option value="other">Other</option>
        </select>
      </div>

      {isLoading ? (
        <p className="text-sm text-slate-500">Loading queue...</p>
      ) : (
        <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
          {reportsData?.items.map((rep) => (
            <ReportCard key={rep.id} report={rep} linkPrefix="/authority/cases" />
          ))}
        </div>
      )}
    </div>
  );
};
