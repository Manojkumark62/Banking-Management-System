from fastapi import APIRouter, Depends, Request
from sqlalchemy.orm import Session
from database import get_db
from services.notification import NotificationService
from schemas.notification import NotificationCreate
from dependencies.authentication import get_current_active_user
from dependencies.roles import require_permissions


router = APIRouter(
    prefix="/notifications",
    tags=["Notifications"],
    dependencies=[Depends(get_current_active_user)]
)

@router.post("/")
def send_notification(
    notification: NotificationCreate,
    request: Request,
    db: Session = Depends(get_db),
    current_user=Depends(get_current_active_user)
):
    return NotificationService(db).send_notification(
        request,
        notification
    )

@router.get("/user/{user_id}")
def get_notifications(
    user_id: int,
    db: Session = Depends(get_db),
    current_user=Depends(get_current_active_user)
):
    return NotificationService(db).get_notifications(
        user_id
    )

@router.put("/{notification_id}/read")
def mark_as_read(
    notification_id: int,
    request: Request,
    db: Session = Depends(get_db),
    current_user=Depends(get_current_active_user)
):
    return NotificationService(db).mark_as_read(
        request,
        notification_id
    )

