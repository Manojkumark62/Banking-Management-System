from sqlalchemy import Column, Integer, String, DateTime, ForeignKey
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from database import Base

class Beneficiary(Base):
    __tablename__ = "beneficiaries"

    id = Column(Integer, primary_key=True, index=True)
    customer_id = Column(Integer, ForeignKey("customers.id", ondelete="CASCADE"), nullable=False)
    account_id = Column(Integer, ForeignKey("accounts.id", ondelete="CASCADE"), nullable=False)

    beneficiary_name = Column(String(150), nullable=False)
    nickname = Column(String(100), nullable=True)

    beneficiary_account_number = Column(String(30), nullable=False)
    bank_name = Column(String(150), nullable=False)
    branch_name = Column(String(150), nullable=True)
    ifsc_code = Column(String(20), nullable=False)

    status = Column(String(20), default="ACTIVE", nullable=False)

    created_at = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)
    updated_at = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now(), nullable=False)

    customer = relationship("Customer")
    account = relationship("Account", back_populates="beneficiaries")
    scheduled_transfers = relationship("ScheduledTransfer", back_populates="beneficiary", cascade="all, delete-orphan")

    def __repr__(self):
        return f"<Beneficiary(name='{self.beneficiary_name}')>"