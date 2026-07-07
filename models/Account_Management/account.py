from sqlalchemy import Column, Integer, String, Float, Date, DateTime, ForeignKey
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from database import Base

class Account(Base):
    __tablename__ = "accounts"

    id = Column(Integer, primary_key=True, index=True)
    customer_id = Column(Integer, ForeignKey("customers.id", ondelete="CASCADE"), nullable=False)
    branch_id = Column(Integer, ForeignKey("branches.id"), nullable=False)
    account_type_id = Column(Integer, ForeignKey("account_types.id"), nullable=False)

    account_number = Column(String(30), unique=True, nullable=False, index=True)
    currency = Column(String(10), default="INR", nullable=False)

    balance = Column(Float, default=0, nullable=False)
    available_balance = Column(Float, default=0, nullable=False)
    minimum_balance = Column(Float, default=0, nullable=False)

    status = Column(String(20), default="ACTIVE", nullable=False)
    opened_date = Column(Date, nullable=False)
    closed_date = Column(Date, nullable=True)

    created_at = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)
    updated_at = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now(), nullable=False)

    customer = relationship("Customer", back_populates="accounts")
    branch = relationship("Branch", back_populates="accounts")
    account_type = relationship("AccountType", back_populates="accounts")

    joint_holders = relationship("JointAccountHolder", back_populates="account", cascade="all, delete-orphan")
    fixed_deposits = relationship("FixedDeposit", back_populates="account", cascade="all, delete-orphan")
    recurring_deposits = relationship("RecurringDeposit", back_populates="account", cascade="all, delete-orphan")

    transactions = relationship(
        "Transaction",
        foreign_keys="Transaction.account_id",
        back_populates="account",
        cascade="all, delete-orphan",
    )
    beneficiaries = relationship("Beneficiary", back_populates="account")
    cards = relationship("Card", back_populates="account")
    outgoing_transactions = relationship(
        "Transaction",
        foreign_keys="Transaction.from_account_id",
        back_populates="from_account",
    )
    incoming_transactions = relationship(
        "Transaction",
        foreign_keys="Transaction.to_account_id",
        back_populates="to_account",
    )

    def __repr__(self):
        return f"<Account(account_number='{self.account_number}')>"