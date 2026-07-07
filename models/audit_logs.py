from sqlalchemy import Column, Integer, String, Text, DateTime, ForeignKey
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from database import Base

class AuditLog(Base):
    __tablename__ = "audit_logs"

    id = Column(Integer, primary_key=True, index=True)

    user_id = Column(Integer, ForeignKey("users.id"), nullable=True)

    module = Column(String(100), nullable=False)
    action = Column(String(50), nullable=False)

    table_name = Column(String(100), nullable=False)
    record_id = Column(Integer, nullable=False)

    old_values = Column(Text, nullable=True)
    new_values = Column(Text, nullable=True)

    ip_address = Column(String(50), nullable=True)
    request_method = Column(String(20), nullable=True)
    endpoint = Column(String(255), nullable=True)

    status = Column(String(20), default="SUCCESS", nullable=False)

    created_at = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)

    user = relationship("User")

    def __repr__(self):
        return f"<AuditLog(module='{self.module}', action='{self.action}')>"