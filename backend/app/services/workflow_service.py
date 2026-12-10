from typing import Optional
from sqlalchemy.orm import Session
from app.core.permissions import REPORT_STATUSES, can_transition
from app.models.assignment import Assignment
from app.models.audit_event import AuditEvent
from app.models.report import Report, ResolutionEvidence
from app.models.status_event import StatusEvent
from app.models.user import User
from app.services.notification_service import notification_service


class WorkflowService:
    def transition_status(
        self,
        db: Session,
        report: Report,
        actor: User,
        new_status: str,
        note: str,
    ) -> Report:
        if new_status not in REPORT_STATUSES:
            raise ValueError(f"Invalid target status '{new_status}'.")
        if not can_transition(report.status, new_status):
            raise ValueError(
                f"Transition from '{report.status}' to '{new_status}' is not allowed."
            )

        old_status = report.status
        report.status = new_status

        db.add(
            StatusEvent(
                report_id=report.id,
                actor_id=actor.id,
                old_status=old_status,
                new_status=new_status,
                note=note,
            )
        )
        db.add(
            AuditEvent(
                actor_id=actor.id,
                action="report.status_changed",
                entity_type="report",
                entity_id=report.id,
                audit_metadata={"old_status": old_status, "new_status": new_status, "note": note},
            )
        )

        notification_service.create_notification(
            db,
            user_id=report.reporter_id,
            notif_type="report_status_updated",
            payload={
                "report_id": report.id,
                "title": report.title,
                "old_status": old_status,
                "new_status": new_status,
                "note": note,
            },
        )

        db.commit()
        db.refresh(report)
        return report

    def assign_report(
        self,
        db: Session,
        report: Report,
        actor: User,
        department_id: str,
        assignee_id: Optional[str],
        notes: Optional[str],
    ) -> Assignment:
        # Mark prior active assignments as reassigned
        active_prev = (
            db.query(Assignment)
            .filter(Assignment.report_id == report.id, Assignment.status == "active")
            .all()
        )
        for prev in active_prev:
            prev.status = "reassigned"

        assignment = Assignment(
            report_id=report.id,
            department_id=department_id,
            assignee_id=assignee_id,
            status="active",
            notes=notes,
        )
        db.add(assignment)

        if report.status in ("submitted", "under_review", "reopened"):
            old_status = report.status
            report.status = "assigned"
            db.add(
                StatusEvent(
                    report_id=report.id,
                    actor_id=actor.id,
                    old_status=old_status,
                    new_status="assigned",
                    note=notes or "Assigned to department team.",
                )
            )

        db.add(
            AuditEvent(
                actor_id=actor.id,
                action="report.assigned",
                entity_type="report",
                entity_id=report.id,
                audit_metadata={"department_id": department_id, "assignee_id": assignee_id},
            )
        )

        if assignee_id:
            notification_service.create_notification(
                db,
                user_id=assignee_id,
                notif_type="case_assigned",
                payload={"report_id": report.id, "title": report.title},
            )

        db.commit()
        db.refresh(assignment)
        return assignment

    def add_resolution_evidence(
        self,
        db: Session,
        report: Report,
        actor: User,
        object_key: str,
        notes: Optional[str],
    ) -> ResolutionEvidence:
        evidence = ResolutionEvidence(
            report_id=report.id,
            submitted_by=actor.id,
            object_key=object_key,
            notes=notes,
            review_state="pending_verification",
        )
        db.add(evidence)

        if report.status == "in_progress":
            old_status = report.status
            report.status = "resolved"
            db.add(
                StatusEvent(
                    report_id=report.id,
                    actor_id=actor.id,
                    old_status=old_status,
                    new_status="resolved",
                    note=notes or "Resolution evidence uploaded; awaiting verification.",
                )
            )

        notification_service.create_notification(
            db,
            user_id=report.reporter_id,
            notif_type="resolution_evidence_uploaded",
            payload={"report_id": report.id, "title": report.title},
        )

        db.commit()
        db.refresh(evidence)
        return evidence

    def verify_resolution(
        self,
        db: Session,
        report: Report,
        actor: User,
        outcome: str,
        note: Optional[str],
    ) -> Report:
        latest_evidence = (
            db.query(ResolutionEvidence)
            .filter(ResolutionEvidence.report_id == report.id)
            .order_by(ResolutionEvidence.created_at.desc())
            .first()
        )
        if latest_evidence:
            latest_evidence.review_state = outcome

        if outcome == "disputed" and report.status == "resolved":
            report.status = "reopened"
            db.add(
                StatusEvent(
                    report_id=report.id,
                    actor_id=actor.id,
                    old_status="resolved",
                    new_status="reopened",
                    note=note or "Citizen disputed resolution; case reopened.",
                )
            )
        else:
            db.add(
                AuditEvent(
                    actor_id=actor.id,
                    action=f"report.verification_{outcome}",
                    entity_type="report",
                    entity_id=report.id,
                    audit_metadata={"note": note or ""},
                )
            )

        db.commit()
        db.refresh(report)
        return report


workflow_service = WorkflowService()
