from typing import Any, Dict, List
from app.core.config import settings


class ExplainablePriorityEngine:
    """
    Section 7.4 Explainable Priority Recommendation:
    Transparent rules-based baseline combining issue type criticality, NLP urgency signals,
    nearby duplicate report count, and recurrence. Produces explicit factor contributions
    for authorized human review.
    """

    RULES_VERSION = settings.AI_PRIORITY_RULES_VERSION

    CATEGORY_BASE_WEIGHTS: Dict[str, float] = {
        "water": 32.0,
        "road_infrastructure": 30.0,
        "waste_sanitation": 28.0,
        "public_utilities": 26.0,
        "environment": 27.0,
        "other": 18.0,
    }

    def score(
        self,
        category: str,
        urgency_signals: List[str],
        duplicate_candidate_count: int,
        image_confidence: float,
    ) -> Dict[str, Any]:
        base = self.CATEGORY_BASE_WEIGHTS.get(category, 20.0)
        urgency_contrib = min(30.0, len(urgency_signals) * 12.0)
        cluster_contrib = min(25.0, duplicate_candidate_count * 8.0)
        evidence_contrib = round(image_confidence * 13.0, 2)

        raw_total = min(100.0, round(base + urgency_contrib + cluster_contrib + evidence_contrib, 2))

        if raw_total >= 75.0:
            level = "critical"
        elif raw_total >= 55.0:
            level = "high"
        elif raw_total >= 35.0:
            level = "medium"
        else:
            level = "low"

        return {
            "priority_score": raw_total,
            "priority_level": level,
            "factors": [
                {"factor": "category_baseline", "points": base, "detail": f"Category '{category}' base weight"},
                {
                    "factor": "safety_urgency_signals",
                    "points": urgency_contrib,
                    "detail": f"Detected signals: {urgency_signals}" if urgency_signals else "No acute safety keywords",
                },
                {
                    "factor": "nearby_corroboration",
                    "points": cluster_contrib,
                    "detail": f"{duplicate_candidate_count} nearby similar report(s) within 350m",
                },
                {
                    "factor": "visual_evidence_confidence",
                    "points": evidence_contrib,
                    "detail": f"Calibrated evidence confidence {image_confidence}",
                },
            ],
            "advisory_notice": "Priority is an explainable recommendation for authorized human review, not an automated legal or public-danger determination.",
            "rules_version": self.RULES_VERSION,
        }
