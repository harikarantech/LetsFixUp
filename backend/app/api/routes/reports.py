from typing import Optional
from fastapi import APIRouter, Depends, Header, HTTPException, Query, Response, status
from sqlalchemy.orm import Session
from app.api.deps import get_current_user, is_privileged_user, require_roles
from app.core.permissions import mask_coordinates_for_public
from app.core.security import generate_signed_media_url
from app.db.database import get_db
from app.models.audit_event import AuditEvent
from app.models.report import Report
from app.models.user import User
from app.schemas.common import PaginatedResponse
from app.schemas.report import (
    ReportCreateRequest,
    ReportDetailOut,
    ReportMediaOut,
    ReportSummaryOut,
    ResolutionEvidenceOut,
    ResolutionEvidenceRequest,
    StatusEventOut,
    StatusUpdateRequest,
    VerificationRequest,
)
from app.services.report_service import report_service
from app.services.storage_service import storage_service
from app.services.workflow_service import workflow_service
from app.utils.geo import haversine_meters
from app.workers.tasks import enqueue_report_ai_pipeline

router = APIRouter(tags=["Reports & Geospatial"])


def _build_detail(db: Session, report: Report, current_user: User) -> ReportDetailOut:
    privileged = is_privileged_user(db, current_user) or report.reporter_id == current_user.id
    summary = report_service.serialize_report_summary(report, is_privileged=privileged)

    media_out = [
        ReportMediaOut(
            id=m.id,
            object_key=m.object_key,
            media_type=m.media_type,
            checksum=m.checksum,
            signed_url=generate_signed_media_url(m.object_key),
            created_at=m.created_at,
        )
        for m in report.media
    ]
    evidence_out = [
        ResolutionEvidenceOut(
            id=e.id,
            submitted_by=e.submitted_by,
            object_key=e.object_key,
            signed_url=generate_signed_media_url(e.object_key),
            notes=e.notes,
            review_state=e.review_state,
            created_at=e.created_at,
        )
        for e in report.resolution_evidence
    ]
    events_out = [StatusEventOut.model_validate(ev) for ev in report.status_events]

    return ReportDetailOut(
        **summary,
        reporter_id=report.reporter_id,
        organization_id=report.organization_id,
        service_area_id=report.service_area_id,
        media=media_out,
        status_events=events_out,
        resolution_evidence=evidence_out,
    )


@router.post("/reports", response_model=ReportDetailOut, status_code=status.HTTP_202_ACCEPTED)
def create_report(
    payload: ReportCreateRequest,
    idempotency_key: Optional[str] = Header(default=None, alias="Idempotency-Key"),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    try:
        report = report_service.create_report(db, current_user, payload, idempotency_key=idempotency_key)
    except ValueError as exc:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(exc)) from exc

    enqueue_report_ai_pipeline(db, report.id)
    db.refresh(report)
    return _build_detail(db, report, current_user)


@router.get("/reports", response_model=PaginatedResponse[ReportSummaryOut])
def list_reports(
    category: Optional[str] = Query(default=None),
    status_filter: Optional[str] = Query(default=None, alias="status"),
    mine_only: bool = Query(default=False),
    page: int = Query(default=1, ge=1),
    page_size: int = Query(default=20, ge=1, le=100),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    q = db.query(Report)
    if category:
        q = q.filter(Report.category == category)
    if status_filter:
        q = q.filter(Report.status == status_filter)
    if mine_only:
        q = q.filter(Report.reporter_id == current_user.id)

    total = q.count()
    items = (
        q.order_by(Report.priority_score.desc(), Report.created_at.desc())
        .offset((page - 1) * page_size)
        .limit(page_size)
        .all()
    )
    privileged = is_privileged_user(db, current_user)
    serialized = [
        ReportSummaryOut(
            **report_service.serialize_report_summary(
                r, is_privileged=(privileged or r.reporter_id == current_user.id)
            )
        )
        for r in items
    ]
    return PaginatedResponse(items=serialized, total=total, page=page, page_size=page_size)


@router.get("/reports/{report_id}", response_model=ReportDetailOut)
def get_report_detail(
    report_id: str,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    report = db.query(Report).filter(Report.id == report_id).first()
    if not report:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Report not found.")
    return _build_detail(db, report, current_user)


@router.patch("/reports/{report_id}/status", response_model=ReportDetailOut)
def update_report_status(
    report_id: str,
    payload: StatusUpdateRequest,
    db: Session = Depends(get_db),
    actor: User = Depends(require_roles("authority", "admin")),
):
    report = db.query(Report).filter(Report.id == report_id).first()
    if not report:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Report not found.")
    try:
        updated = workflow_service.transition_status(db, report, actor, payload.new_status, payload.note)
    except ValueError as exc:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(exc)) from exc
    return _build_detail(db, updated, actor)


@router.post("/reports/{report_id}/resolution-evidence", response_model=ReportDetailOut, status_code=status.HTTP_201_CREATED)
def submit_resolution_evidence(
    report_id: str,
    payload: ResolutionEvidenceRequest,
    db: Session = Depends(get_db),
    actor: User = Depends(require_roles("authority", "admin")),
):
    report = db.query(Report).filter(Report.id == report_id).first()
    if not report:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Report not found.")
    workflow_service.add_resolution_evidence(db, report, actor, payload.object_key, payload.notes)
    db.refresh(report)
    return _build_detail(db, report, actor)


@router.post("/reports/{report_id}/verification", response_model=ReportDetailOut)
def verify_report_resolution(
    report_id: str,
    payload: VerificationRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    report = db.query(Report).filter(Report.id == report_id).first()
    if not report:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Report not found.")
    if report.reporter_id != current_user.id and not is_privileged_user(db, current_user):
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Not authorized to verify this report.")
    updated = workflow_service.verify_resolution(db, report, current_user, payload.outcome, payload.note)
    return _build_detail(db, updated, current_user)


@router.get("/geo/nearby", response_model=list[ReportSummaryOut])
def search_nearby_reports(
    lat: float = Query(..., ge=-90.0, le=90.0),
    lng: float = Query(..., ge=-180.0, le=180.0),
    radius_meters: float = Query(default=1500.0, ge=50.0, le=25000.0),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    deg_delta = (radius_meters / 111320.0) * 1.25
    candidates = (
        db.query(Report)
        .filter(
            Report.status != "rejected",
            Report.latitude.between(lat - deg_delta, lat + deg_delta),
            Report.longitude.between(lng - deg_delta, lng + deg_delta),
        )
        .limit(200)
        .all()
    )

    privileged = is_privileged_user(db, current_user)
    nearby = []
    for r in candidates:
        dist = haversine_meters(lat, lng, r.latitude, r.longitude)
        if dist <= radius_meters:
            summary = report_service.serialize_report_summary(
                r,
                is_privileged=(privileged or r.reporter_id == current_user.id),
                distance_m=dist,
            )
            nearby.append((dist, ReportSummaryOut(**summary)))

    nearby.sort(key=lambda item: item[0])
    return [item[1] for item in nearby]


@router.delete("/reports/{report_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_report(
    report_id: str,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    report = db.query(Report).filter(Report.id == report_id).first()
    if not report:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Report not found.")

    is_owner = report.reporter_id == current_user.id
    privileged = is_privileged_user(db, current_user)

    if not is_owner and not privileged:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="You are not authorized to delete this report.",
        )

    if is_owner and not privileged and report.status not in ("submitted", "under_review"):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Cannot delete a report once it is '{report.status}'.",
        )

    for media_item in report.media:
        storage_service.delete_bytes(media_item.object_key)
    for ev_item in report.resolution_evidence:
        storage_service.delete_bytes(ev_item.object_key)

    db.add(
        AuditEvent(
            actor_id=current_user.id,
            action="report.deleted",
            entity_type="report",
            entity_id=report.id,
            audit_metadata={"title": report.title, "status_at_deletion": report.status},
        )
    )

    db.delete(report)
    db.commit()
    return Response(status_code=status.HTTP_204_NO_CONTENT)
