from sqlalchemy import Column, Integer, String, DateTime, ForeignKey
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from database import Base

class JointAccountHolder(Base):
    __tablename__ = "joint_account_holders"

    id = Column(Integer, primary_key=True, index=True)
    account_id = Column(Integer, ForeignKey("accounts.id", ondelete="CASCADE"), nullable=False)
    customer_id = Column(Integer, ForeignKey("customers.id", ondelete="CASCADE"), nullable=False)
    holder_type = Column(String(30), default="JOINT", nullable=False)

    created_at = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)

    account = relationship("Account", back_populates="joint_holders")
    customer = relationship("Customer")

    def __repr__(self):
        return f"<JointAccountHolder(account_id={self.account_id}, customer_id={self.customer_id})>"