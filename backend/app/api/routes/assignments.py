from typing import List
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from app.api.deps import get_current_user, require_roles
from app.db.database import get_db
from app.models.assignment import Assignment
from app.models.report import Report
from app.models.user import User
from app.schemas.workflow import AssignmentCreateRequest, AssignmentOut
from app.services.workflow_service import workflow_service

router = APIRouter(tags=["Workflow & Assignments"])


@router.post("/reports/{report_id}/assignments", response_model=AssignmentOut, status_code=status.HTTP_201_CREATED)
def assign_report(
    report_id: str,
    payload: AssignmentCreateRequest,
    db: Session = Depends(get_db),
    actor: User = Depends(require_roles("authority", "admin")),
):
    report = db.query(Report).filter(Report.id == report_id).first()
    if not report:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Report not found.")

    assignment = workflow_service.assign_report(
        db,
        report=report,
        actor=actor,
        department_id=payload.department_id,
        assignee_id=payload.assignee_id,
        notes=payload.notes,
    )
    return AssignmentOut.model_validate(assignment)


@router.get("/reports/{report_id}/assignments", response_model=List[AssignmentOut])
def list_report_assignments(
    report_id: str,
    db: Session = Depends(get_db),
    _: User = Depends(get_current_user),
):
    items = (
        db.query(Assignment)
        .filter(Assignment.report_id == report_id)
        .order_by(Assignment.created_at.desc())
        .all()
    )
    return [AssignmentOut.model_validate(a) for a in items]
