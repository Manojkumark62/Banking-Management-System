from sqlalchemy import Column, Integer, String, Float, Date, DateTime, ForeignKey
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from database import Base

class Payroll(Base):
    __tablename__ = "payrolls"

    id = Column(Integer, primary_key=True, index=True)

    employee_id = Column(Integer, ForeignKey("employees.id", ondelete="CASCADE"), nullable=False)

    payroll_month = Column(Integer, nullable=False)
    payroll_year = Column(Integer, nullable=False)

    basic_salary = Column(Float, nullable=False)
    allowances = Column(Float, default=0, nullable=False)
    deductions = Column(Float, default=0, nullable=False)

    net_salary = Column(Float, nullable=False)

    payment_date = Column(Date, nullable=True)

    status = Column(String(20), default="PENDING", nullable=False)

    created_at = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)

    employee = relationship("Employee", back_populates="payrolls")

    def __repr__(self):
        return f"<Payroll(employee_id={self.employee_id})>"