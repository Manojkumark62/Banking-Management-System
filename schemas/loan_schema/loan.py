from datetime import date, datetime
from typing import Optional
from pydantic import BaseModel, ConfigDict


class LoanBase(BaseModel):
    application_id: int
    sanctioned_amount: float
    interest_rate: float
    tenure_months: int
    emi_amount: float
    outstanding_amount: float
    disbursement_date: date
    maturity_date: date


class LoanCreate(LoanBase):
    pass


class LoanUpdate(BaseModel):
    outstanding_amount: Optional[float] = None
    emi_amount: Optional[float] = None
    maturity_date: Optional[date] = None
    status: Optional[str] = None


class LoanResponse(LoanBase):
    id: int
    loan_number: str
    status: str
    created_at: datetime
    updated_at: datetime

    model_config = ConfigDict(from_attributes=True)