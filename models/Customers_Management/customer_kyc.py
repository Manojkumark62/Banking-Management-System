from sqlalchemy import Column, Integer, String, Text, Date, DateTime, ForeignKey
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from database import Base

class CustomerKyc(Base):
    __tablename__ = "customer_kyc"

    id = Column(Integer, primary_key=True, index=True)
    customer_id = Column(Integer, ForeignKey("customers.id", ondelete="CASCADE"), unique=True, nullable=False)

    document_type = Column(String(50), nullable=False)
    document_number = Column(String(100), nullable=False)

    issue_date = Column(Date, nullable=True)
    expiry_date = Column(Date, nullable=True)

    verified_by = Column(Integer, ForeignKey("users.id"), nullable=True)
    verified_at = Column(DateTime(timezone=True), nullable=True)

    status = Column(String(20), default="PENDING", nullable=False)
    remarks = Column(Text, nullable=True)

    created_at = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)

    customer = relationship("Customer", back_populates="kyc")

    def __repr__(self):
        return f"<CustomerKyc(customer_id={self.customer_id})>"