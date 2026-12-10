from sqlalchemy import Column, DateTime, Float, ForeignKey, JSON, String, UniqueConstraint
from app.db.base import Base
from app.models.user import new_uuid, utcnow


class DuplicateGroup(Base):
    __tablename__ = "duplicate_groups"

    id = Column(String(36), primary_key=True, default=new_uuid)
    status = Column(String(32), nullable=False, default="active")
    canonical_report_id = Column(String(36), ForeignKey("reports.id"), nullable=False)
    reviewer_id = Column(String(36), ForeignKey("users.id"), nullable=True)
    created_at = Column(DateTime(timezone=True), nullable=False, default=utcnow)


class DuplicateCandidate(Base):
    __tablename__ = "duplicate_candidates"
    __table_args__ = (UniqueConstraint("report_id", "candidate_report_id", name="uq_report_candidate"),)

    id = Column(String(36), primary_key=True, default=new_uuid)
    report_id = Column(String(36), ForeignKey("reports.id", ondelete="CASCADE"), nullable=False, index=True)
    candidate_report_id = Column(String(36), ForeignKey("reports.id", ondelete="CASCADE"), nullable=False, index=True)
    duplicate_group_id = Column(String(36), ForeignKey("duplicate_groups.id"), nullable=True)
    score = Column(Float, nullable=False)
    explanation = Column(JSON, nullable=False, default=dict)
    review_state = Column(String(32), nullable=False, default="pending")
    reviewed_by = Column(String(36), ForeignKey("users.id"), nullable=True)
    created_at = Column(DateTime(timezone=True), nullable=False, default=utcnow)
