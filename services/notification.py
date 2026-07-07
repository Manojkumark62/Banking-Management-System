from fastapi import HTTPException, Request
from sqlalchemy.orm import Session

from models.Notifications import Notification
from models.Authentication.user import User

from schemas.notification import NotificationCreate

from dependencies.audit_log import create_audit_log


class NotificationService:

    def __init__(self, db: Session):
        self.db = db

    def send_notification(
        self,
        request: Request,
        notification: NotificationCreate
    ):

        user = (
            self.db.query(User)
            .filter(User.id == notification.user_id)
            .first()
        )

        if not user:
            raise HTTPException(
                status_code=404,
                detail="User not found"
            )

        new_notification = Notification(
            user_id=notification.user_id,
            title=notification.title,
            message=notification.message,
            notification_type=notification.notification_type,
            module=notification.module,
            is_read=False
        )

        self.db.add(new_notification)
        self.db.commit()
        self.db.refresh(new_notification)

        create_audit_log(
            db=self.db,
            request=request,
            user_id=notification.user_id,
            module="NOTIFICATION",
            action="SEND",
            table_name="notifications",
            record_id=new_notification.id,
            old_values=None,
            new_values=str(new_notification.__dict__),
            status="SUCCESS"
        )

        return {
            "success": True,
            "message": "Notification sent successfully.",
            "data": new_notification
        }

    def get_notifications(self, user_id: int):

        notifications = (
            self.db.query(Notification)
            .filter(Notification.user_id == user_id)
            .order_by(Notification.created_at.desc())
            .all()
        )

        return {
            "success": True,
            "count": len(notifications),
            "data": notifications
        }

    def mark_as_read(
        self,
        request: Request,
        notification_id: int
    ):

        notification = (
            self.db.query(Notification)
            .filter(Notification.id == notification_id)
            .first()
        )

        if not notification:
            raise HTTPException(
                status_code=404,
                detail="Notification not found"
            )

        notification.is_read = True

        self.db.commit()
        self.db.refresh(notification)

        create_audit_log(
            db=self.db,
            request=request,
            user_id=notification.user_id,
            module="NOTIFICATION",
            action="MARK_READ",
            table_name="notifications",
            record_id=notification.id,
            old_values=None,
            new_values=str(notification.__dict__),
            status="SUCCESS"
        )

        return {
            "success": True,
            "message": "Notification marked as read.",
            "data": notification
        }