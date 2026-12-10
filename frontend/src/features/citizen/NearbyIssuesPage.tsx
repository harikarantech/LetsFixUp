import React, { useState } from "react";
import { useQuery } from "@tanstack/react-query";
import { Compass } from "lucide-react";
import { reportsApi } from "../../services/api";
import { useGeolocation } from "../../hooks/useGeolocation";
import { IssueMap } from "../../components/maps/IssueMap";
import { ReportCard } from "../../components/reports/ReportCard";

export const NearbyIssuesPage: React.FC = () => {
  const [coords, setCoords] = useState<[number, number]>([13.0827, 80.2707]);
  const [radius, setRadius] = useState<number>(3000);
  const { captureLocation, loading } = useGeolocation();

  const { data: nearby = [], isFetching } = useQuery({
    queryKey: ["nearby-reports", coords[0], coords[1], radius],
    queryFn: () => reportsApi.nearby(coords[0], coords[1], radius),
  });

  const locateMe = async () => {
    const pos = await captureLocation();
    if (pos) setCoords([pos.lat, pos.lng]);
  };

  return (
    <div className="space-y-5">
      <div className="flex flex-wrap items-center justify-between gap-3">
        <div>
          <h1 className="text-2xl font-bold text-slate-900">Nearby Civic Issues</h1>
          <p className="text-xs text-slate-500">
            Public coordinates are coarsened (~110m) to protect citizen home privacy.
          </p>
        </div>

        <div className="flex items-center gap-2">
          <select
            value={radius}
            onChange={(e) => setRadius(Number(e.target.value))}
            className="rounded-lg border border-slate-300 px-3 py-2 text-xs bg-white"
          >
            <option value={1000}>Within 1 km</option>
            <option value={3000}>Within 3 km</option>
            <option value={10000}>Within 10 km</option>
          </select>
          <button
            type="button"
            onClick={locateMe}
            disabled={loading}
            className="inline-flex items-center gap-1.5 px-3 py-2 rounded-lg bg-civic-700 text-white text-xs font-semibold"
          >
            <Compass className="w-4 h-4" /> Center on Me
          </button>
        </div>
      </div>

      <IssueMap
        center={coords}
        zoom={13}
        reports={nearby}
        onSelectPoint={(lat, lng) => setCoords([lat, lng])}
        heightClass="h-80"
      />

      <div className="space-y-3">
        <h2 className="text-sm font-bold text-slate-800">
          {isFetching ? "Searching area..." : `${nearby.length} issue(s) found near selected pin`}
        </h2>
        <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
          {nearby.map((r) => (
            <ReportCard key={r.id} report={r} linkPrefix="/citizen/reports" />
          ))}
        </div>
      </div>
    </div>
  );
};
