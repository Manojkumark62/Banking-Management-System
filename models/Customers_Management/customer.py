from sqlalchemy import Column, Integer, String, Date, DateTime, ForeignKey
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from database import Base

class Customer(Base):
    __tablename__ = "customers"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), unique=True, nullable=False)

    customer_number = Column(String(30), unique=True, nullable=False, index=True)
    first_name = Column(String(100), nullable=False)
    middle_name = Column(String(100), nullable=True)
    last_name = Column(String(100), nullable=False)

    gender = Column(String(20), nullable=False)
    date_of_birth = Column(Date, nullable=False)
    marital_status = Column(String(30), nullable=True)

    email = Column(String(150), unique=True, nullable=False)
    mobile = Column(String(20), unique=True, nullable=False)

    occupation = Column(String(100), nullable=True)
    annual_income = Column(String(50), nullable=True)
    nationality = Column(String(100), nullable=True)

    kyc_status = Column(String(20), default="PENDING", nullable=False)
    status = Column(String(20), default="ACTIVE", nullable=False)

    created_at = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)
    updated_at = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now(), nullable=False)

    user = relationship("User", back_populates="customer")
    addresses = relationship("CustomerAddress", back_populates="customer", cascade="all, delete-orphan")
    kyc = relationship("CustomerKyc", back_populates="customer", uselist=False, cascade="all, delete-orphan")
    nominees = relationship("CustomerNominee", back_populates="customer", cascade="all, delete-orphan")
    documents = relationship("CustomerDocument", back_populates="customer", cascade="all, delete-orphan")
    accounts = relationship("Account", back_populates="customer")

    def __repr__(self):
        return f"<Customer(customer_number='{self.customer_number}')>"