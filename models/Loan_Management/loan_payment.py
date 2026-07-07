from sqlalchemy import Column, Integer, String, Float, DateTime, ForeignKey
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from database import Base

class LoanPayment(Base):
    __tablename__ = "loan_payments"

    id = Column(Integer, primary_key=True, index=True)

    loan_id = Column(Integer, ForeignKey("loans.id", ondelete="CASCADE"), nullable=False)
    transaction_id = Column(Integer, ForeignKey("transactions.id"), nullable=True)

    payment_reference = Column(String(50), unique=True, nullable=False, index=True)

    installment_number = Column(Integer, nullable=False)

    amount = Column(Float, nullable=False)
    payment_mode = Column(String(30), nullable=False)

    payment_date = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)

    remarks = Column(String(255), nullable=True)

    created_at = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)

    loan = relationship("Loan", back_populates="payments")
    transaction = relationship("Transaction")

    def __repr__(self):
        return f"<LoanPayment(reference='{self.payment_reference}')>"