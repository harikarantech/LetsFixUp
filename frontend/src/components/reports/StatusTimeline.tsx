import React from "react";
import { CheckCircle2 } from "lucide-react";
import { StatusEvent } from "../../types";
import { formatDateTime, STATUS_LABELS } from "../../utils/formatters";

export const StatusTimeline: React.FC<{ events: StatusEvent[] }> = ({ events }) => (
  <ol className="relative border-l-2 border-slate-200 ml-3 space-y-5 py-1">
    {events.map((ev) => (
      <li key={ev.id} className="ml-6">
        <span className="absolute -left-2.5 flex items-center justify-center w-5 h-5 bg-civic-600 rounded-full ring-4 ring-white">
          <CheckCircle2 className="w-3 h-3 text-white" />
        </span>
        <div className="flex flex-wrap items-center justify-between gap-2">
          <h4 className="text-sm font-semibold text-slate-900">
            {STATUS_LABELS[ev.new_status]}
          </h4>
          <time className="text-xs text-slate-500">{formatDateTime(ev.created_at)}</time>
        </div>
        {ev.note && <p className="text-sm text-slate-600 mt-1">{ev.note}</p>}
      </li>
    ))}
  </ol>
);
