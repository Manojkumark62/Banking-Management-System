from sqlalchemy import Column, Integer, String, Text, Date, DateTime, ForeignKey
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from database import Base

class CustomerNominee(Base):
    __tablename__ = "customer_nominees"

    id = Column(Integer, primary_key=True, index=True)
    customer_id = Column(Integer, ForeignKey("customers.id", ondelete="CASCADE"), nullable=False)

    nominee_name = Column(String(150), nullable=False)
    relationship_type = Column(String(50), nullable=False)
    date_of_birth = Column(Date, nullable=True)

    mobile = Column(String(20), nullable=True)
    address = Column(Text, nullable=True)

    share_percentage = Column(Integer, default=100, nullable=False)
    status = Column(String(20), default="ACTIVE", nullable=False)

    created_at = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)

    customer = relationship("Customer", back_populates="nominees")

    def __repr__(self):
        return f"<CustomerNominee(customer_id={self.customer_id})>"