from typing import List
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from app.api.deps import get_current_user, require_roles
from app.db.database import get_db
from app.models.audit_event import AuditEvent
from app.models.duplicate_group import DuplicateCandidate, DuplicateGroup
from app.models.prediction import AIJob, AIPrediction
from app.models.report import Report
from app.models.user import User
from app.schemas.ai import (
    AIJobOut,
    AIPredictionOut,
    DuplicateCandidateOut,
    DuplicateReviewRequest,
    ReportAIResponse,
)

router = APIRouter(tags=["AI Intelligence & Governance"])


@router.get("/reports/{report_id}/ai", response_model=ReportAIResponse)
def get_report_ai_predictions(
    report_id: str,
    db: Session = Depends(get_db),
    _: User = Depends(get_current_user),
):
    report = db.query(Report).filter(Report.id == report_id).first()
    if not report:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Report not found.")

    jobs = db.query(AIJob).filter(AIJob.report_id == report_id).all()
    preds = db.query(AIPrediction).filter(AIPrediction.report_id == report_id).order_by(AIPrediction.created_at.desc()).all()

    return ReportAIResponse(
        report_id=report.id,
        ai_processing_state=report.ai_processing_state,
        jobs=[AIJobOut.model_validate(j) for j in jobs],
        predictions=[AIPredictionOut.model_validate(p) for p in preds],
    )


@router.get("/reports/{report_id}/duplicates", response_model=List[DuplicateCandidateOut])
def get_duplicate_candidates(
    report_id: str,
    db: Session = Depends(get_db),
    _: User = Depends(get_current_user),
):
    candidates = (
        db.query(DuplicateCandidate)
        .filter(DuplicateCandidate.report_id == report_id)
        .order_by(DuplicateCandidate.score.desc())
        .all()
    )
    out: List[DuplicateCandidateOut] = []
    for c in candidates:
        other = db.query(Report).filter(Report.id == c.candidate_report_id).first()
        out.append(
            DuplicateCandidateOut(
                id=c.id,
                report_id=c.report_id,
                candidate_report_id=c.candidate_report_id,
                candidate_title=other.title if other else None,
                candidate_status=other.status if other else None,
                score=c.score,
                explanation=c.explanation,
                review_state=c.review_state,
                created_at=c.created_at,
            )
        )
    return out


@router.post("/reports/{report_id}/duplicate-review", response_model=DuplicateCandidateOut)
def review_duplicate_candidate(
    report_id: str,
    payload: DuplicateReviewRequest,
    db: Session = Depends(get_db),
    reviewer: User = Depends(require_roles("authority", "admin")),
):
    cand = (
        db.query(DuplicateCandidate)
        .filter(
            DuplicateCandidate.id == payload.candidate_id,
            DuplicateCandidate.report_id == report_id,
        )
        .first()
    )
    if not cand:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Duplicate candidate not found.")

    cand.review_state = payload.decision
    cand.reviewed_by = reviewer.id

    if payload.decision == "confirmed":
        group = DuplicateGroup(
            status="active",
            canonical_report_id=cand.candidate_report_id,
            reviewer_id=reviewer.id,
        )
        db.add(group)
        db.flush()
        cand.duplicate_group_id = group.id

    db.add(
        AuditEvent(
            actor_id=reviewer.id,
            action=f"duplicate_candidate.{payload.decision}",
            entity_type="duplicate_candidate",
            entity_id=cand.id,
            audit_metadata={"report_id": report_id, "candidate_report_id": cand.candidate_report_id},
        )
    )
    db.commit()
    db.refresh(cand)

    other = db.query(Report).filter(Report.id == cand.candidate_report_id).first()
    return DuplicateCandidateOut(
        id=cand.id,
        report_id=cand.report_id,
        candidate_report_id=cand.candidate_report_id,
        candidate_title=other.title if other else None,
        candidate_status=other.status if other else None,
        score=cand.score,
        explanation=cand.explanation,
        review_state=cand.review_state,
        created_at=cand.created_at,
    )
