from datetime import date, datetime
from typing import Optional
from pydantic import BaseModel, ConfigDict


class EmployeeAttendanceBase(BaseModel):
    employee_id: int
    attendance_date: date
    check_in: Optional[datetime] = None
    check_out: Optional[datetime] = None
    working_hours: float
    status: str


class EmployeeAttendanceCreate(EmployeeAttendanceBase):
    pass


class EmployeeAttendanceUpdate(BaseModel):
    check_in: Optional[datetime] = None
    check_out: Optional[datetime] = None
    working_hours: Optional[float] = None
    status: Optional[str] = None


class EmployeeAttendanceResponse(EmployeeAttendanceBase):
    id: int
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)