from sqlalchemy import Column, Integer, String, Date, DateTime, ForeignKey
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from database import Base

class EmployeeLeave(Base):
    __tablename__ = "employee_leaves"

    id = Column(Integer, primary_key=True, index=True)

    employee_id = Column(Integer, ForeignKey("employees.id", ondelete="CASCADE"), nullable=False)
    approved_by = Column(Integer, ForeignKey("employees.id"), nullable=True)

    leave_type = Column(String(50), nullable=False)

    from_date = Column(Date, nullable=False)
    to_date = Column(Date, nullable=False)

    total_days = Column(Integer, nullable=False)

    reason = Column(String(255), nullable=True)

    status = Column(String(20), default="PENDING", nullable=False)

    applied_date = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)

    employee = relationship("Employee", foreign_keys=[employee_id], back_populates="leaves")
    approver = relationship("Employee", foreign_keys=[approved_by], back_populates="approved_leaves")

    def __repr__(self):
        return f"<EmployeeLeave(employee_id={self.employee_id})>"