from datetime import datetime
from typing import Optional
from pydantic import BaseModel, ConfigDict


class NotificationBase(BaseModel):
    user_id: int
    title: str
    message: str
    notification_type: str
    module: str


class NotificationCreate(NotificationBase):
    pass


class NotificationUpdate(BaseModel):
    title: Optional[str] = None
    message: Optional[str] = None
    is_read: Optional[bool] = None
    status: Optional[str] = None
    read_at: Optional[datetime] = None


class NotificationResponse(NotificationBase):
    id: int
    is_read: bool
    status: str
    sent_at: datetime
    read_at: Optional[datetime]
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)