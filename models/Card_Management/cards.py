from sqlalchemy import Column, Integer, String, Boolean, Date, DateTime, ForeignKey
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from database import Base

class Card(Base):
    __tablename__ = "cards"

    id = Column(Integer, primary_key=True, index=True)
    account_id = Column(Integer, ForeignKey("accounts.id", ondelete="CASCADE"), nullable=False)

    card_number = Column(String(20), unique=True, nullable=False, index=True)
    card_type = Column(String(20), nullable=False)  # DEBIT / CREDIT
    card_holder_name = Column(String(150), nullable=False)

    expiry_month = Column(Integer, nullable=False)
    expiry_year = Column(Integer, nullable=False)

    cvv_hash = Column(String(255), nullable=False)
    pin_hash = Column(String(255), nullable=False)

    issue_date = Column(Date, nullable=False)
    expiry_date = Column(Date, nullable=False)

    status = Column(String(20), default="ACTIVE", nullable=False)
    is_contactless_enabled = Column(Boolean, default=True, nullable=False)

    created_at = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)
    updated_at = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now(), nullable=False)

    account = relationship("Account", back_populates="cards")
    limits = relationship("CardLimit", back_populates="card", uselist=False, cascade="all, delete-orphan")

    def __repr__(self):
        return f"<Card(card_number='{self.card_number}')>"