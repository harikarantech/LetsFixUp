import React from "react";
import { Info } from "lucide-react";

export const ScopeDisclaimer: React.FC = () => (
  <div className="rounded-lg bg-slate-100 border border-slate-200 p-3 text-xs text-slate-600 flex items-start gap-2.5">
    <Info className="w-4 h-4 text-civic-600 shrink-0 mt-0.5" />
    <p>
      <strong>Platform Scope Notice:</strong> LetsFixUP AI complements official municipal and government
      grievance channels. Submitting a report here initiates structured tracking and AI-assisted triage, and
      does not imply formal statutory filing unless an authorized agency integration confirms receipt.
    </p>
  </div>
);
