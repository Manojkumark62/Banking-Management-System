from datetime import date, datetime
from typing import Optional
from pydantic import BaseModel, ConfigDict, EmailStr


class EmployeeBase(BaseModel):
    user_id: int
    branch_id: int
    first_name: str
    last_name: str
    email: EmailStr
    mobile: str
    designation: str
    department: str
    joining_date: date
    salary: float


class EmployeeCreate(EmployeeBase):
    pass


class EmployeeUpdate(BaseModel):
    branch_id: Optional[int] = None
    first_name: Optional[str] = None
    last_name: Optional[str] = None
    email: Optional[EmailStr] = None
    mobile: Optional[str] = None
    designation: Optional[str] = None
    department: Optional[str] = None
    salary: Optional[float] = None
    status: Optional[str] = None


class EmployeeResponse(EmployeeBase):
    id: int
    employee_code: str
    status: str
    created_at: datetime
    updated_at: datetime

    model_config = ConfigDict(from_attributes=True)