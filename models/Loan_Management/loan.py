from sqlalchemy import Column, Integer, String, Float, Date, DateTime, ForeignKey
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from database import Base

class Loan(Base):
    __tablename__ = "loans"

    id = Column(Integer, primary_key=True, index=True)

    loan_number = Column(String(30), unique=True, nullable=False, index=True)
    application_id = Column(Integer, ForeignKey("loan_applications.id", ondelete="CASCADE"), nullable=False)

    sanctioned_amount = Column(Float, nullable=False)
    interest_rate = Column(Float, nullable=False)
    tenure_months = Column(Integer, nullable=False)

    emi_amount = Column(Float, nullable=False)
    outstanding_amount = Column(Float, nullable=False)

    disbursement_date = Column(Date, nullable=False)
    maturity_date = Column(Date, nullable=False)

    status = Column(String(20), default="ACTIVE", nullable=False)

    created_at = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)
    updated_at = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now(), nullable=False)

    loan_application = relationship("LoanApplication", back_populates="loan")
    repayment_schedule = relationship("LoanRepaymentSchedule", back_populates="loan", cascade="all, delete-orphan")
    payments = relationship("LoanPayment", back_populates="loan", cascade="all, delete-orphan")

    def __repr__(self):
        return f"<Loan(loan_number='{self.loan_number}')>"