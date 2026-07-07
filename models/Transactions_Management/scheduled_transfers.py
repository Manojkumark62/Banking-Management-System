from sqlalchemy import Column, Integer, String, Float, Date, DateTime, ForeignKey
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from database import Base


class ScheduledTransfer(Base):
    __tablename__ = "scheduled_transfers"

    id = Column(Integer, primary_key=True, index=True)

    customer_id = Column(Integer, ForeignKey("customers.id", ondelete="CASCADE"), nullable=False)
    account_id = Column(Integer, ForeignKey("accounts.id", ondelete="CASCADE"), nullable=False)
    beneficiary_id = Column(Integer, ForeignKey("beneficiaries.id", ondelete="CASCADE"), nullable=False)

    amount = Column(Float, nullable=False)

    frequency = Column(String(20), nullable=False)      # DAILY | WEEKLY | MONTHLY
    next_run_date = Column(Date, nullable=False)
    end_date = Column(Date, nullable=True)

    remarks = Column(String(255), nullable=True)

    status = Column(String(20), default="ACTIVE", nullable=False)

    created_at = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)
    updated_at = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now(), nullable=False)

    customer = relationship("Customer")
    account = relationship("Account")
    beneficiary = relationship("Beneficiary", back_populates="scheduled_transfers")

    def __repr__(self):
        return f"<ScheduledTransfer(id={self.id})>"