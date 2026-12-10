from sqlalchemy import Boolean, Column, DateTime, ForeignKey, JSON, String
from app.db.base import Base
from app.models.user import new_uuid, utcnow


class Notification(Base):
    __tablename__ = "notifications"

    id = Column(String(36), primary_key=True, default=new_uuid)
    user_id = Column(String(36), ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)
    type = Column(String(64), nullable=False)
    payload = Column(JSON, nullable=False, default=dict)
    delivery_status = Column(String(32), nullable=False, default="delivered")
    is_read = Column(Boolean, nullable=False, default=False)
    created_at = Column(DateTime(timezone=True), nullable=False, default=utcnow)
