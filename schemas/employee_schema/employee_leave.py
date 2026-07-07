from datetime import date, datetime
from typing import Optional
from pydantic import BaseModel, ConfigDict


class EmployeeLeaveBase(BaseModel):
    employee_id: int
    leave_type: str
    from_date: date
    to_date: date
    total_days: int
    reason: Optional[str] = None


class EmployeeLeaveCreate(EmployeeLeaveBase):
    pass


class EmployeeLeaveUpdate(BaseModel):
    approved_by: Optional[int] = None
    status: Optional[str] = None
    reason: Optional[str] = None


class EmployeeLeaveResponse(EmployeeLeaveBase):
    id: int
    approved_by: Optional[int]
    status: str
    applied_date: datetime

    model_config = ConfigDict(from_attributes=True)