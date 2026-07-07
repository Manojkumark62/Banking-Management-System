from sqlalchemy import Column, Integer, Float, DateTime, ForeignKey
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from database import Base

class CardLimit(Base):
    __tablename__ = "card_limits"

    id = Column(Integer, primary_key=True, index=True)
    card_id = Column(Integer, ForeignKey("cards.id", ondelete="CASCADE"), unique=True, nullable=False)

    atm_limit = Column(Float, default=0, nullable=False)
    pos_limit = Column(Float, default=0, nullable=False)
    online_limit = Column(Float, default=0, nullable=False)
    international_limit = Column(Float, default=0, nullable=False)

    daily_transaction_limit = Column(Integer, default=10, nullable=False)

    created_at = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)
    updated_at = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now(), nullable=False)

    card = relationship("Card", back_populates="limits")

    def __repr__(self):
        return f"<CardLimit(card_id={self.card_id})>"