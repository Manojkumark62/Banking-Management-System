from sqlalchemy import Column, Integer, String, Text, Boolean, DateTime, ForeignKey
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from database import Base

class Notification(Base):
    __tablename__ = "notifications"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False)

    title = Column(String(255), nullable=False)
    message = Column(Text, nullable=False)

    notification_type = Column(String(30), nullable=False)  # EMAIL | SMS | PUSH | IN_APP
    module = Column(String(50), nullable=False)  # AUTH | ACCOUNT | TRANSACTION | LOAN | CARD

    is_read = Column(Boolean, default=False, nullable=False)
    status = Column(String(20), default="SENT", nullable=False)

    sent_at = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)
    read_at = Column(DateTime(timezone=True), nullable=True)

    created_at = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)

    user = relationship("User")

    def __repr__(self):
        return f"<Notification(id={self.id}, type='{self.notification_type}')>"