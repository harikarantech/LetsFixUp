import math
import re
from datetime import timedelta
from typing import Any, Dict, List
from sqlalchemy.orm import Session
from app.models.duplicate_group import DuplicateCandidate
from app.models.report import Report
from app.utils.geo import haversine_meters


class DuplicateDetectorService:
    """
    Section 7.2 Duplicate Candidate Detection:
    Retrieves nearby reports within a configurable radius and time window,
    scores geospatial + temporal + category + lexical/semantic similarity,
    and stores ranked candidate matches for human reviewer confirmation (no auto-merge).
    """

    RADIUS_METERS = 350.0
    TIME_WINDOW_DAYS = 14
    MIN_CANDIDATE_SCORE = 0.45

    @staticmethod
    def _tokenize(text: str) -> set[str]:
        return set(re.findall(r"[\w\u0B80-\u0BFF\u0900-\u097F]{3,}", text.lower()))

    def _text_similarity(self, text_a: str, text_b: str) -> float:
        tokens_a = self._tokenize(text_a)
        tokens_b = self._tokenize(text_b)
        if not tokens_a or not tokens_b:
            return 0.0
        intersection = len(tokens_a & tokens_b)
        denom = math.sqrt(len(tokens_a) * len(tokens_b))
        return intersection / denom if denom else 0.0

    def find_and_store_candidates(self, db: Session, report: Report) -> List[Dict[str, Any]]:
        window_start = report.created_at - timedelta(days=self.TIME_WINDOW_DAYS)
        # Bounding box pre-filter (~0.004 deg is ~440m near equator/India)
        lat_delta = 0.0045
        lng_delta = 0.0045

        nearby_reports = (
            db.query(Report)
            .filter(
                Report.id != report.id,
                Report.status != "rejected",
                Report.created_at >= window_start,
                Report.latitude.between(report.latitude - lat_delta, report.latitude + lat_delta),
                Report.longitude.between(report.longitude - lng_delta, report.longitude + lng_delta),
            )
            .limit(50)
            .all()
        )

        results: List[Dict[str, Any]] = []
        source_text = f"{report.title} {report.description}"

        for other in nearby_reports:
            dist_m = haversine_meters(report.latitude, report.longitude, other.latitude, other.longitude)
            if dist_m > self.RADIUS_METERS:
                continue

            geo_score = max(0.0, 1.0 - (dist_m / self.RADIUS_METERS))
            cat_score = 1.0 if other.category == report.category else 0.25
            text_score = self._text_similarity(source_text, f"{other.title} {other.description}")

            hours_apart = abs((report.created_at - other.created_at).total_seconds()) / 3600.0
            temporal_score = max(0.0, 1.0 - (hours_apart / (self.TIME_WINDOW_DAYS * 24.0)))

            combined_score = round(
                0.35 * geo_score + 0.30 * cat_score + 0.25 * text_score + 0.10 * temporal_score,
                4,
            )

            if combined_score < self.MIN_CANDIDATE_SCORE:
                continue

            explanation = {
                "distance_meters": round(dist_m, 1),
                "same_category": other.category == report.category,
                "geo_similarity": round(geo_score, 3),
                "text_similarity": round(text_score, 3),
                "temporal_similarity": round(temporal_score, 3),
                "policy": "Candidate only — requires authorized human review before grouping.",
            }

            existing = (
                db.query(DuplicateCandidate)
                .filter(
                    DuplicateCandidate.report_id == report.id,
                    DuplicateCandidate.candidate_report_id == other.id,
                )
                .first()
            )
            if not existing:
                cand = DuplicateCandidate(
                    report_id=report.id,
                    candidate_report_id=other.id,
                    score=combined_score,
                    explanation=explanation,
                    review_state="pending",
                )
                db.add(cand)

            results.append(
                {
                    "candidate_report_id": other.id,
                    "candidate_title": other.title,
                    "score": combined_score,
                    "explanation": explanation,
                }
            )

        db.flush()
        results.sort(key=lambda x: x["score"], reverse=True)
        return results
