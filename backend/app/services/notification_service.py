from typing import Any, Dict, List
from sqlalchemy.orm import Session
from app.models.notification import Notification


class NotificationService:
    def create_notification(
        self,
        db: Session,
        user_id: str,
        notif_type: str,
        payload: Dict[str, Any],
    ) -> Notification:
        notif = Notification(
            user_id=user_id,
            type=notif_type,
            payload=payload,
            delivery_status="delivered",
            is_read=False,
        )
        db.add(notif)
        db.flush()
        return notif

    def list_user_notifications(self, db: Session, user_id: str, limit: int = 50) -> List[Notification]:
        return (
            db.query(Notification)
            .filter(Notification.user_id == user_id)
            .order_by(Notification.created_at.desc())
            .limit(limit)
            .all()
        )


notification_service = NotificationService()
