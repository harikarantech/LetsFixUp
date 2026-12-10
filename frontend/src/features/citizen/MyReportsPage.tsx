import React from "react";
import { useQuery } from "@tanstack/react-query";
import { reportsApi } from "../../services/api";
import { ReportCard } from "../../components/reports/ReportCard";

export const MyReportsPage: React.FC = () => {
  const { data, isLoading } = useQuery({
    queryKey: ["my-reports"],
    queryFn: () => reportsApi.list({ mine_only: true }),
  });

  return (
    <div className="space-y-4">
      <h1 className="text-2xl font-bold text-slate-900">My Submitted Reports</h1>
      {isLoading ? (
        <p className="text-sm text-slate-500">Loading...</p>
      ) : data?.items.length ? (
        <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
          {data.items.map((rep) => (
            <ReportCard key={rep.id} report={rep} linkPrefix="/citizen/reports" />
          ))}
        </div>
      ) : (
        <p className="text-sm text-slate-600">No reports submitted yet.</p>
      )}
    </div>
  );
};
