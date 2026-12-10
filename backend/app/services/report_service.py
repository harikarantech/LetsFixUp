from typing import Optional
from sqlalchemy.orm import Session
from app.core.config import settings
from app.core.permissions import ISSUE_CATEGORIES, mask_coordinates_for_public
from app.models.audit_event import AuditEvent
from app.models.prediction import AIJob
from app.models.report import OutboxEvent, Report
from app.models.status_event import StatusEvent
from app.models.user import User
from app.schemas.report import ReportCreateRequest


class ReportService:
    def create_report(
        self,
        db: Session,
        reporter: User,
        payload: ReportCreateRequest,
        idempotency_key: Optional[str] = None,
    ) -> Report:
        if payload.category not in ISSUE_CATEGORIES:
            raise ValueError(f"Unsupported issue category '{payload.category}'.")

        if idempotency_key:
            existing = db.query(Report).filter(Report.idempotency_key == idempotency_key).first()
            if existing:
                return existing

        report = Report(
            reporter_id=reporter.id,
            organization_id=payload.organization_id,
            service_area_id=payload.service_area_id,
            category=payload.category,
            title=payload.title.strip(),
            description=payload.description.strip(),
            latitude=payload.latitude,
            longitude=payload.longitude,
            address=payload.address.strip() if payload.address else None,
            status="submitted",
            ai_processing_state="queued",
            idempotency_key=idempotency_key,
            consent_granted=payload.consent_granted,
        )
        db.add(report)
        db.flush()

        # Append-only initial status event
        db.add(
            StatusEvent(
                report_id=report.id,
                actor_id=reporter.id,
                old_status=None,
                new_status="submitted",
                note="Report submitted by citizen.",
            )
        )

        # Queue AI jobs (Section 7 AI job lifecycle)
        for task_type, model_ver in [
            ("image_classification", settings.AI_IMAGE_MODEL_VERSION),
            ("nlp_analysis", settings.AI_NLP_MODEL_VERSION),
            ("duplicate_detection", "geo-lexical-v1.0"),
            ("priority_scoring", settings.AI_PRIORITY_RULES_VERSION),
        ]:
            db.add(
                AIJob(
                    report_id=report.id,
                    task_type=task_type,
                    status="queued",
                    attempts=0,
                    model_version=model_ver,
                    input_reference={"report_id": report.id},
                )
            )

        # Transactional Outbox entry (Section 3)
        db.add(
            OutboxEvent(
                aggregate_type="report",
                aggregate_id=report.id,
                event_type="report.created",
                payload={"report_id": report.id},
            )
        )

        # Audit trail
        db.add(
            AuditEvent(
                actor_id=reporter.id,
                action="report.created",
                entity_type="report",
                entity_id=report.id,
                audit_metadata={"category": report.category},
            )
        )

        db.commit()
        db.refresh(report)
        return report

    def serialize_report_summary(self, report: Report, is_privileged: bool, distance_m: Optional[float] = None) -> dict:
        if is_privileged:
            lat, lng = report.latitude, report.longitude
            coarsened = False
        else:
            lat, lng = mask_coordinates_for_public(
                report.latitude,
                report.longitude,
                settings.PUBLIC_COORDINATE_PRECISION_DECIMALS,
            )
            coarsened = True

        return {
            "id": report.id,
            "category": report.category,
            "title": report.title,
            "description": report.description,
            "latitude": lat,
            "longitude": lng,
            "coordinates_coarsened": coarsened,
            "address": report.address,
            "status": report.status,
            "ai_processing_state": report.ai_processing_state,
            "priority_score": report.priority_score,
            "priority_level": report.priority_level,
            "distance_meters": round(distance_m, 1) if distance_m is not None else None,
            "created_at": report.created_at,
            "updated_at": report.updated_at,
        }


report_service = ReportService()
