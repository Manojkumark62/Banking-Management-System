from sqlalchemy import Column, Integer, String, Float, Date, DateTime, ForeignKey
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from database import Base

class LoanApplication(Base):
    __tablename__ = "loan_applications"

    id = Column(Integer, primary_key=True, index=True)
    application_number = Column(String(30), unique=True, nullable=False, index=True)

    customer_id = Column(Integer, ForeignKey("customers.id", ondelete="CASCADE"), nullable=False)
    loan_type_id = Column(Integer, ForeignKey("loan_types.id"), nullable=False)

    requested_amount = Column(Float, nullable=False)
    requested_tenure = Column(Integer, nullable=False)
    annual_income = Column(Float, nullable=False)
    purpose = Column(String(255), nullable=True)

    status = Column(String(20), default="PENDING", nullable=False)

    applied_date = Column(Date, nullable=False)
    approved_date = Column(Date, nullable=True)
    rejected_date = Column(Date, nullable=True)

    approved_by = Column(Integer, ForeignKey("employees.id"), nullable=True)

    created_at = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)
    updated_at = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now(), nullable=False)

    customer = relationship("Customer")
    loan_type = relationship("LoanType", back_populates="loan_applications")
    loan = relationship("Loan", back_populates="loan_application", uselist=False)

    def __repr__(self):
        return f"<LoanApplication(application_number='{self.application_number}')>"