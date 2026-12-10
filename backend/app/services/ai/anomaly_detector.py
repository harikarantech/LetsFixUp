import math
from collections import defaultdict
from datetime import datetime, timedelta, timezone
from typing import Any, Dict, List
from sqlalchemy.orm import Session
from app.models.report import Report
from app.utils.geo import grid_cell_id


class AnomalyDetectorService:
    """
    Section 7.5 Spatial-Temporal Anomaly Detection:
    Aggregates reports by geographic grid cell and category over recent vs. baseline
    windows to alert analysts to unusual surges for human verification.
    """

    def detect_hotspots_and_anomalies(self, db: Session, recent_days: int = 7) -> List[Dict[str, Any]]:
        now = datetime.now(timezone.utc)
        recent_cutoff = now - timedelta(days=recent_days)
        baseline_cutoff = now - timedelta(days=recent_days * 4)

        reports = (
            db.query(Report)
            .filter(Report.status != "rejected", Report.created_at >= baseline_cutoff)
            .all()
        )

        cell_recent: Dict[str, List[Report]] = defaultdict(list)
        cell_baseline_counts: Dict[str, int] = defaultdict(int)
        cell_centers: Dict[str, tuple[float, float]] = {}

        for r in reports:
            cid, clat, clng = grid_cell_id(r.latitude, r.longitude)
            cell_centers[cid] = (clat, clng)
            created = r.created_at if r.created_at.tzinfo else r.created_at.replace(tzinfo=timezone.utc)
            if created >= recent_cutoff:
                cell_recent[cid].append(r)
            else:
                cell_baseline_counts[cid] += 1

        hotspots: List[Dict[str, Any]] = []
        for cid, items in cell_recent.items():
            count = len(items)
            # Expected weekly rate over previous 3 weeks
            expected = max(1.0, cell_baseline_counts[cid] / 3.0)
            std_dev = max(1.0, math.sqrt(expected))
            z_score = round((count - expected) / std_dev, 2)

            cat_counts: Dict[str, int] = defaultdict(int)
            for item in items:
                cat_counts[item.category] += 1
            dominant_cat = max(cat_counts, key=cat_counts.get)
            avg_priority = round(sum(i.priority_score for i in items) / count, 2)
            clat, clng = cell_centers[cid]

            hotspots.append(
                {
                    "cell_id": cid,
                    "center_lat": clat,
                    "center_lng": clng,
                    "report_count": count,
                    "dominant_category": dominant_cat,
                    "avg_priority_score": avg_priority,
                    "is_anomaly": bool(count >= 3 and z_score >= 2.0),
                    "anomaly_z_score": z_score,
                }
            )

        hotspots.sort(key=lambda h: (h["report_count"], h["avg_priority_score"]), reverse=True)
        return hotspots
