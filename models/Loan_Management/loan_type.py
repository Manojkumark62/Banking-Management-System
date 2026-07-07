from sqlalchemy import Column, Integer, String, Float, DateTime
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from database import Base

class LoanType(Base):
    __tablename__ = "loan_types"

    id = Column(Integer, primary_key=True, index=True)
    loan_name = Column(String(100), unique=True, nullable=False)
    description = Column(String(255), nullable=True)
    interest_rate = Column(Float, nullable=False)
    minimum_amount = Column(Float, nullable=False)
    maximum_amount = Column(Float, nullable=False)
    minimum_tenure = Column(Integer, nullable=False)
    maximum_tenure = Column(Integer, nullable=False)
    processing_fee = Column(Float, default=0, nullable=False)
    status = Column(String(20), default="ACTIVE", nullable=False)

    created_at = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)
    updated_at = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now(), nullable=False)

    loan_applications = relationship("LoanApplication", back_populates="loan_type")

    def __repr__(self):
        return f"<LoanType(name='{self.loan_name}')>"