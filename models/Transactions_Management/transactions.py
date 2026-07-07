from sqlalchemy import Column, Integer, String, Float, DateTime, ForeignKey
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from database import Base


class Transaction(Base):
    __tablename__ = "transactions"

    id = Column(Integer, primary_key=True, index=True)

    transaction_reference = Column(String(50), unique=True, nullable=False, index=True)

    account_id = Column(Integer, ForeignKey("accounts.id", ondelete="CASCADE"), nullable=False)
    from_account_id = Column(Integer, ForeignKey("accounts.id"), nullable=True)
    to_account_id = Column(Integer, ForeignKey("accounts.id"), nullable=True)

    transaction_type = Column(String(30), nullable=False)
    transaction_mode = Column(String(30), nullable=False)

    amount = Column(Float, nullable=False)
    charges = Column(Float, default=0, nullable=False)

    opening_balance = Column(Float, nullable=False)
    closing_balance = Column(Float, nullable=False)

    remarks = Column(String(255), nullable=True)

    status = Column(String(20), default="SUCCESS", nullable=False)

    transaction_date = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)

    created_at = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)

    account = relationship("Account", foreign_keys=[account_id], back_populates="transactions")
    from_account = relationship("Account", foreign_keys=[from_account_id], back_populates="outgoing_transactions")
    to_account = relationship("Account", foreign_keys=[to_account_id], back_populates="incoming_transactions")

    def __repr__(self):
        return f"<Transaction(reference='{self.transaction_reference}')>"