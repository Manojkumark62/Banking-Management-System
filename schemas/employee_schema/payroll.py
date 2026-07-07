from datetime import date, datetime
from typing import Optional
from pydantic import BaseModel, ConfigDict


class PayrollBase(BaseModel):
    employee_id: int
    payroll_month: int
    payroll_year: int
    basic_salary: float
    allowances: float
    deductions: float


class PayrollCreate(PayrollBase):
    pass


class PayrollUpdate(BaseModel):
    allowances: Optional[float] = None
    deductions: Optional[float] = None
    net_salary: Optional[float] = None
    payment_date: Optional[date] = None
    status: Optional[str] = None


class PayrollResponse(PayrollBase):
    id: int
    net_salary: float
    payment_date: Optional[date]
    status: str
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)