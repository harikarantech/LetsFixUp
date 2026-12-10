from sqlalchemy import Boolean, Column, DateTime, Float, ForeignKey, JSON, String, Text
from sqlalchemy.orm import relationship
from app.db.base import Base
from app.models.user import new_uuid, utcnow


class Report(Base):
    __tablename__ = "reports"

    id = Column(String(36), primary_key=True, default=new_uuid)
    reporter_id = Column(String(36), ForeignKey("users.id"), nullable=False, index=True)
    organization_id = Column(String(36), ForeignKey("organizations.id"), nullable=True, index=True)
    service_area_id = Column(String(36), ForeignKey("service_areas.id"), nullable=True, index=True)
    category = Column(String(64), nullable=False, index=True)
    title = Column(String(200), nullable=False)
    description = Column(Text, nullable=False)
    latitude = Column(Float, nullable=False, index=True)
    longitude = Column(Float, nullable=False, index=True)
    address = Column(String(300), nullable=True)
    status = Column(String(32), nullable=False, default="submitted", index=True)
    ai_processing_state = Column(String(32), nullable=False, default="queued")
    priority_score = Column(Float, nullable=False, default=0.0)
    priority_level = Column(String(24), nullable=False, default="medium")
    idempotency_key = Column(String(128), nullable=True, unique=True)
    consent_granted = Column(Boolean, nullable=False, default=True)
    created_at = Column(DateTime(timezone=True), nullable=False, default=utcnow, index=True)
    updated_at = Column(DateTime(timezone=True), nullable=False, default=utcnow, onupdate=utcnow)

    media = relationship("ReportMedia", back_populates="report", cascade="all, delete-orphan")
    ai_jobs = relationship("AIJob", back_populates="report", cascade="all, delete-orphan")
    ai_predictions = relationship("AIPrediction", back_populates="report", cascade="all, delete-orphan")
    status_events = relationship(
        "StatusEvent",
        back_populates="report",
        cascade="all, delete-orphan",
        order_by="StatusEvent.created_at",
    )
    assignments = relationship("Assignment", back_populates="report", cascade="all, delete-orphan")
    resolution_evidence = relationship("ResolutionEvidence", back_populates="report", cascade="all, delete-orphan")


class ResolutionEvidence(Base):
    __tablename__ = "resolution_evidence"

    id = Column(String(36), primary_key=True, default=new_uuid)
    report_id = Column(String(36), ForeignKey("reports.id", ondelete="CASCADE"), nullable=False, index=True)
    submitted_by = Column(String(36), ForeignKey("users.id"), nullable=False)
    object_key = Column(String(512), nullable=False)
    notes = Column(Text, nullable=True)
    review_state = Column(String(32), nullable=False, default="pending_verification")
    created_at = Column(DateTime(timezone=True), nullable=False, default=utcnow)

    report = relationship("Report", back_populates="resolution_evidence")


class OutboxEvent(Base):
    __tablename__ = "transactional_outbox"

    id = Column(String(36), primary_key=True, default=new_uuid)
    aggregate_type = Column(String(64), nullable=False)
    aggregate_id = Column(String(64), nullable=False, index=True)
    event_type = Column(String(64), nullable=False)
    payload = Column(JSON, nullable=False, default=dict)
    published = Column(Boolean, nullable=False, default=False, index=True)
    created_at = Column(DateTime(timezone=True), nullable=False, default=utcnow)
