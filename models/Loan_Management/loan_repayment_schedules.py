from sqlalchemy import Column, Integer, String, Float, Date, DateTime, ForeignKey
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from database import Base

class LoanRepaymentSchedule(Base):
    __tablename__ = "loan_repayment_schedule"

    id = Column(Integer, primary_key=True, index=True)

    loan_id = Column(Integer, ForeignKey("loans.id", ondelete="CASCADE"), nullable=False)

    installment_number = Column(Integer, nullable=False)

    due_date = Column(Date, nullable=False)

    principal_amount = Column(Float, nullable=False)
    interest_amount = Column(Float, nullable=False)
    emi_amount = Column(Float, nullable=False)

    paid_amount = Column(Float, default=0, nullable=False)
    pending_amount = Column(Float, nullable=False)

    status = Column(String(20), default="PENDING", nullable=False)

    created_at = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)

    loan = relationship("Loan", back_populates="repayment_schedule")

    def __repr__(self):
        return f"<LoanRepaymentSchedule(loan_id={self.loan_id}, installment={self.installment_number})>"