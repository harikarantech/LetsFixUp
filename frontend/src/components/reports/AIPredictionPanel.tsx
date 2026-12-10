import React from "react";
import { Brain, AlertTriangle, Check, X } from "lucide-react";
import { DuplicateCandidate, ReportAIResponse } from "../../types";
import { CATEGORY_LABELS } from "../../utils/formatters";
import { Card } from "../ui/Card";

interface Props {
  aiData?: ReportAIResponse;
  duplicates?: DuplicateCandidate[];
  canReviewDuplicates?: boolean;
  onReviewDuplicate?: (candidateId: string, decision: "confirmed" | "rejected") => void;
}

export const AIPredictionPanel: React.FC<Props> = ({
  aiData,
  duplicates = [],
  canReviewDuplicates = false,
  onReviewDuplicate,
}) => {
  if (!aiData) return null;

  const imgPred = aiData.predictions.find((p) => p.task_type === "image_classification");
  const nlpPred = aiData.predictions.find((p) => p.task_type === "nlp_analysis");
  const prioPred = aiData.predictions.find((p) => p.task_type === "priority_scoring");

  return (
    <Card className="p-5 space-y-4">
      <div className="flex items-center justify-between">
        <div className="flex items-center gap-2">
          <Brain className="w-5 h-5 text-civic-600" />
          <h3 className="font-semibold text-slate-900">AI Assistive Triage & Explainability</h3>
        </div>
        <span className="text-xs px-2.5 py-1 rounded-full bg-slate-100 font-medium text-slate-700">
          State: {aiData.ai_processing_state}
        </span>
      </div>

      <p className="text-xs text-slate-500">
        AI outputs are assistive recommendations stored with model versions. Final classification, duplicate
        grouping, and enforcement remain under authorized human review.
      </p>

      <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
        {imgPred && (
          <div className="p-3.5 rounded-lg bg-slate-50 border border-slate-200 text-xs space-y-1">
            <div className="font-semibold text-slate-800">
              Vision Classification ({imgPred.model_version})
            </div>
            <div>
              Suggested:{" "}
              <strong>
                {CATEGORY_LABELS[imgPred.output.predicted_category as keyof typeof CATEGORY_LABELS] ||
                  imgPred.output.predicted_category}
              </strong>{" "}
              ({Math.round(imgPred.confidence * 100)}% confidence)
            </div>
            <div className="text-slate-600">{imgPred.output.review_reason}</div>
          </div>
        )}

        {nlpPred && (
          <div className="p-3.5 rounded-lg bg-slate-50 border border-slate-200 text-xs space-y-1">
            <div className="font-semibold text-slate-800">
              Multilingual NLP ({nlpPred.model_version})
            </div>
            <div>
              Detected Language: <strong>{nlpPred.output.detected_language}</strong> | Suggested:{" "}
              <strong>{nlpPred.output.suggested_category}</strong>
            </div>
            {nlpPred.output.urgency_signals?.length > 0 && (
              <div className="text-amber-700 flex items-center gap-1">
                <AlertTriangle className="w-3.5 h-3.5" />
                Urgency signals: {nlpPred.output.urgency_signals.join(", ")}
              </div>
            )}
          </div>
        )}
      </div>

      {prioPred?.output?.factors && (
        <div className="p-3.5 rounded-lg bg-blue-50/60 border border-blue-200 text-xs space-y-2">
          <div className="font-semibold text-civic-900">
            Explainable Priority Score: {prioPred.output.priority_score} / 100 (
            {prioPred.output.priority_level?.toUpperCase()})
          </div>
          <ul className="space-y-1 text-slate-700">
            {prioPred.output.factors.map((f: any, idx: number) => (
              <li key={idx} className="flex justify-between">
                <span>{f.detail}</span>
                <span className="font-mono font-semibold">+{f.points} pts</span>
              </li>
            ))}
          </ul>
        </div>
      )}

      {duplicates.length > 0 && (
        <div className="space-y-2 pt-2 border-t border-slate-200">
          <h4 className="text-xs font-semibold uppercase tracking-wide text-slate-700">
            Nearby Duplicate Candidates ({duplicates.length})
          </h4>
          {duplicates.map((dup) => (
            <div
              key={dup.id}
              className="p-3 rounded-lg border border-slate-200 flex flex-wrap items-center justify-between gap-2 text-xs"
            >
              <div>
                <p className="font-semibold text-slate-900">
                  {dup.candidate_title || dup.candidate_report_id}
                </p>
                <p className="text-slate-500">
                  Similarity: {Math.round(dup.score * 100)}% • Distance:{" "}
                  {dup.explanation.distance_meters}m • Review: {dup.review_state}
                </p>
              </div>
              {canReviewDuplicates && dup.review_state === "pending" && onReviewDuplicate && (
                <div className="flex items-center gap-2">
                  <button
                    type="button"
                    onClick={() => onReviewDuplicate(dup.id, "confirmed")}
                    className="inline-flex items-center gap-1 px-2.5 py-1 rounded bg-emerald-600 text-white font-medium hover:bg-emerald-700"
                  >
                    <Check className="w-3.5 h-3.5" /> Confirm Group
                  </button>
                  <button
                    type="button"
                    onClick={() => onReviewDuplicate(dup.id, "rejected")}
                    className="inline-flex items-center gap-1 px-2.5 py-1 rounded bg-slate-200 text-slate-800 font-medium hover:bg-slate-300"
                  >
                    <X className="w-3.5 h-3.5" /> Reject
                  </button>
                </div>
              )}
            </div>
          ))}
        </div>
      )}
    </Card>
  );
};
