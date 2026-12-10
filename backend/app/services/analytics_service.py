from collections import defaultdict
from datetime import datetime, timedelta, timezone
from typing import Any, Dict, List
from sqlalchemy.orm import Session
from app.models.report import Report
from app.services.ai.anomaly_detector import AnomalyDetectorService


class AnalyticsService:
    def __init__(self) -> None:
        self.anomaly_detector = AnomalyDetectorService()

    def get_overview(self, db: Session) -> Dict[str, Any]:
        reports: List[Report] = db.query(Report).all()
        total = len(reports)
        resolved_items = [r for r in reports if r.status == "resolved"]
        open_items = [r for r in reports if r.status not in ("resolved", "rejected")]

        resolution_hours: List[float] = []
        for r in resolved_items:
            if r.updated_at and r.created_at:
                diff = (r.updated_at - r.created_at).total_seconds() / 3600.0
                resolution_hours.append(max(0.1, diff))
        avg_hours = round(sum(resolution_hours) / len(resolution_hours), 2) if resolution_hours else 0.0

        cat_counts: Dict[str, int] = defaultdict(int)
        status_counts: Dict[str, int] = defaultdict(int)
        for r in reports:
            cat_counts[r.category] += 1
            status_counts[r.status] += 1

        # Last 7 days trend
        today = datetime.now(timezone.utc).date()
        trend = []
        for offset in range(6, -1, -1):
            day = today - timedelta(days=offset)
            day_str = day.isoformat()
            sub_cnt = sum(1 for r in reports if r.created_at and r.created_at.date() == day)
            res_cnt = sum(
                1 for r in resolved_items if r.updated_at and r.updated_at.date() == day
            )
            trend.append({"date": day_str, "submitted": sub_cnt, "resolved": res_cnt})

        return {
            "total_reports": total,
            "open_reports": len(open_items),
            "resolved_reports": len(resolved_items),
            "avg_resolution_hours": avg_hours,
            "by_category": [{"category": k, "count": v} for k, v in sorted(cat_counts.items())],
            "by_status": [{"status": k, "count": v} for k, v in sorted(status_counts.items())],
            "daily_trend": trend,
        }

    def get_hotspots(self, db: Session) -> List[Dict[str, Any]]:
        return self.anomaly_detector.detect_hotspots_and_anomalies(db)


analytics_service = AnalyticsService()
