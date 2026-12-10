import csv
import io
from typing import List
from fastapi import APIRouter, Depends, Response
from sqlalchemy.orm import Session
from app.api.deps import require_roles
from app.db.database import get_db
from app.models.report import Report
from app.models.user import User
from app.schemas.analytics import AnalyticsOverviewResponse, HotspotCell
from app.services.analytics_service import analytics_service

router = APIRouter(prefix="/analytics", tags=["Analytics & Geospatial Intelligence"])


@router.get("/overview", response_model=AnalyticsOverviewResponse)
def get_analytics_overview(
    db: Session = Depends(get_db),
    _: User = Depends(require_roles("authority", "analyst", "admin")),
):
    return AnalyticsOverviewResponse(**analytics_service.get_overview(db))


@router.get("/hotspots", response_model=List[HotspotCell])
def get_analytics_hotspots(
    db: Session = Depends(get_db),
    _: User = Depends(require_roles("authority", "analyst", "admin")),
):
    return [HotspotCell(**cell) for cell in analytics_service.get_hotspots(db)]


@router.get("/export.csv")
def export_reports_csv(
    db: Session = Depends(get_db),
    _: User = Depends(require_roles("authority", "analyst", "admin")),
):
    reports = db.query(Report).order_by(Report.created_at.desc()).limit(5000).all()
    buf = io.StringIO()
    writer = csv.writer(buf)
    writer.writerow(["id", "category", "title", "status", "priority_level", "priority_score", "created_at"])
    for r in reports:
        writer.writerow([r.id, r.category, r.title, r.status, r.priority_level, r.priority_score, r.created_at.isoformat()])
    return Response(
        content=buf.getvalue(),
        media_type="text/csv",
        headers={"Content-Disposition": "attachment; filename=letsfixup_reports_export.csv"},
    )
