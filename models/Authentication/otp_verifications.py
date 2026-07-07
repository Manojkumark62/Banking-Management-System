from sqlalchemy import Column, Integer, String, Boolean, DateTime, ForeignKey
from sqlalchemy.sql import func
from sqlalchemy.orm import relationship
from database import Base

class OtpVerification(Base):
    __tablename__ = "otp_verifications"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False)
    otp = Column(String(10), nullable=False)
    purpose = Column(String(50), nullable=False)  # LOGIN, REGISTER, FORGOT_PASSWORD, MFA
    channel = Column(String(20), nullable=False)  # EMAIL, SMS
    attempts = Column(Integer, default=0, nullable=False)
    expires_at = Column(DateTime(timezone=True), nullable=False)
    verified_at = Column(DateTime(timezone=True), nullable=True)
    status = Column(Boolean, default=False, nullable=False)
    created_at = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)

    user = relationship("User", back_populates="otp_verifications")

    def __repr__(self):
        return f"<OtpVerification(user_id={self.user_id}, purpose='{self.purpose}')>"