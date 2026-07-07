from sqlalchemy import Column, Integer, String, Float, Date, DateTime, ForeignKey
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from database import Base

class Employee(Base):
    __tablename__ = "employees"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), unique=True, nullable=False)
    branch_id = Column(Integer, ForeignKey("branches.id"), nullable=False)

    employee_code = Column(String(30), unique=True, nullable=False, index=True)

    first_name = Column(String(100), nullable=False)
    last_name = Column(String(100), nullable=False)
    email = Column(String(150), unique=True, nullable=False)
    mobile = Column(String(20), unique=True, nullable=False)

    designation = Column(String(100), nullable=False)
    department = Column(String(100), nullable=False)

    joining_date = Column(Date, nullable=False)

    salary = Column(Float, nullable=False)

    status = Column(String(20), default="ACTIVE", nullable=False)

    created_at = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)
    updated_at = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now(), nullable=False)

    user = relationship("User", back_populates="employee")
    branch = relationship("Branch", back_populates="employees")

    attendance = relationship("EmployeeAttendance", back_populates="employee", cascade="all, delete-orphan")
    leaves = relationship(
        "EmployeeLeave",
        foreign_keys="EmployeeLeave.employee_id",
        back_populates="employee",
        cascade="all, delete-orphan",
    )
    payrolls = relationship("Payroll", back_populates="employee", cascade="all, delete-orphan")
    approved_leaves = relationship(
        "EmployeeLeave",
        foreign_keys="EmployeeLeave.approved_by",
        back_populates="approver",
    )

    def __repr__(self):
        return f"<Employee(code='{self.employee_code}')>"