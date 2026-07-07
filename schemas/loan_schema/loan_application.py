from datetime import date, datetime
from typing import Optional
from pydantic import BaseModel, ConfigDict


class LoanApplicationBase(BaseModel):
    customer_id: int
    loan_type_id: int
    requested_amount: float
    requested_tenure: int
    annual_income: float
    purpose: Optional[str] = None


class LoanApplicationCreate(LoanApplicationBase):
    pass


class LoanApplicationUpdate(BaseModel):
    requested_amount: Optional[float] = None
    requested_tenure: Optional[int] = None
    annual_income: Optional[float] = None
    purpose: Optional[str] = None
    approved_by: Optional[int] = None
    approved_date: Optional[date] = None
    rejected_date: Optional[date] = None
    status: Optional[str] = None


class LoanApplicationResponse(LoanApplicationBase):
    id: int
    application_number: str
    approved_by: Optional[int]
    applied_date: date
    approved_date: Optional[date]
    rejected_date: Optional[date]
    status: str
    created_at: datetime
    updated_at: datetime

    model_config = ConfigDict(from_attributes=True)