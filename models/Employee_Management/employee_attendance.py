from sqlalchemy import Column, Integer, String, Float, Date, DateTime, ForeignKey
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from database import Base

class EmployeeAttendance(Base):
    __tablename__ = "employee_attendance"

    id = Column(Integer, primary_key=True, index=True)
    employee_id = Column(Integer, ForeignKey("employees.id", ondelete="CASCADE"), nullable=False)

    attendance_date = Column(Date, nullable=False)

    check_in = Column(DateTime(timezone=True), nullable=True)
    check_out = Column(DateTime(timezone=True), nullable=True)

    working_hours = Column(Float, default=0, nullable=False)

    status = Column(String(20), default="PRESENT", nullable=False)

    created_at = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)

    employee = relationship("Employee", back_populates="attendance")

    def __repr__(self):
        return f"<EmployeeAttendance(employee_id={self.employee_id})>"