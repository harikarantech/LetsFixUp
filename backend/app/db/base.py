from sqlalchemy.orm import DeclarativeBase


class Base(DeclarativeBase):
    pass


# Import all models so Alembic and Base.metadata.create_all register them
from app.models.user import User, Membership  # noqa: E402, F401
from app.models.organization import Organization, ServiceArea  # noqa: E402, F401
from app.models.department import Department  # noqa: E402, F401
from app.models.report import Report, ResolutionEvidence, OutboxEvent  # noqa: E402, F401
from app.models.report_media import ReportMedia  # noqa: E402, F401
from app.models.prediction import AIJob, AIPrediction  # noqa: E402, F401
from app.models.assignment import Assignment  # noqa: E402, F401
from app.models.duplicate_group import DuplicateGroup, DuplicateCandidate  # noqa: E402, F401
from app.models.status_event import StatusEvent  # noqa: E402, F401
from app.models.notification import Notification  # noqa: E402, F401
from app.models.audit_event import AuditEvent  # noqa: E402, F401
