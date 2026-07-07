from sqlalchemy import Column, Integer, String, Float, Date, DateTime, ForeignKey
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from database import Base

class FixedDeposit(Base):
    __tablename__ = "fixed_deposits"

    id = Column(Integer, primary_key=True, index=True)
    account_id = Column(Integer, ForeignKey("accounts.id", ondelete="CASCADE"), nullable=False)

    fd_number = Column(String(30), unique=True, nullable=False, index=True)
    deposit_amount = Column(Float, nullable=False)
    interest_rate = Column(Float, nullable=False)
    tenure_months = Column(Integer, nullable=False)
    maturity_amount = Column(Float, nullable=False)

    start_date = Column(Date, nullable=False)
    maturity_date = Column(Date, nullable=False)

    status = Column(String(20), default="ACTIVE", nullable=False)

    created_at = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)

    account = relationship("Account", back_populates="fixed_deposits")

    def __repr__(self):
        return f"<FixedDeposit(fd_number='{self.fd_number}')>"