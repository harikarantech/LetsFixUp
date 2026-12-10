import React from "react";
import { Link } from "react-router-dom";
import { MapPin, Clock, ArrowRight } from "lucide-react";
import { ReportSummary } from "../../types";
import { CATEGORY_LABELS, formatDateTime } from "../../utils/formatters";
import { PriorityBadge, StatusBadge } from "../ui/Badge";
import { Card } from "../ui/Card";

export const ReportCard: React.FC<{ report: ReportSummary; linkPrefix?: string }> = ({
  report,
  linkPrefix = "/reports",
}) => (
  <Card className="p-4 hover:border-civic-600 transition-colors">
    <div className="flex flex-wrap items-center justify-between gap-2 mb-2">
      <span className="text-xs font-semibold uppercase tracking-wider text-civic-700">
        {CATEGORY_LABELS[report.category]}
      </span>
      <div className="flex items-center gap-2">
        <PriorityBadge level={report.priority_level} score={report.priority_score} />
        <StatusBadge status={report.status} />
      </div>
    </div>

    <Link to={`${linkPrefix}/${report.id}`} className="block group">
      <h3 className="text-base font-semibold text-slate-900 group-hover:text-civic-700">
        {report.title}
      </h3>
      <p className="text-sm text-slate-600 line-clamp-2 mt-1">{report.description}</p>
    </Link>

    <div className="mt-3 pt-3 border-t border-slate-100 flex flex-wrap items-center justify-between gap-2 text-xs text-slate-500">
      <div className="flex items-center gap-3">
        <span className="inline-flex items-center gap-1">
          <MapPin className="w-3.5 h-3.5" />
          {report.address || `${report.latitude.toFixed(3)}, ${report.longitude.toFixed(3)}`}
          {typeof report.distance_meters === "number" && ` (${Math.round(report.distance_meters)}m away)`}
        </span>
        <span className="inline-flex items-center gap-1">
          <Clock className="w-3.5 h-3.5" />
          {formatDateTime(report.created_at)}
        </span>
      </div>

      <Link
        to={`${linkPrefix}/${report.id}`}
        className="inline-flex items-center gap-1 font-medium text-civic-700 hover:underline"
      >
        View Case <ArrowRight className="w-3.5 h-3.5" />
      </Link>
    </div>
  </Card>
);
