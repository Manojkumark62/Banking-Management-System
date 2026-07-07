from datetime import date, datetime
from typing import Optional
from pydantic import BaseModel, ConfigDict


class RecurringDepositBase(BaseModel):
    account_id: int
    monthly_amount: float
    interest_rate: float
    tenure_months: int
    start_date: date
    maturity_date: date


class RecurringDepositCreate(RecurringDepositBase):
    pass


class RecurringDepositUpdate(BaseModel):
    monthly_amount: Optional[float] = None
    interest_rate: Optional[float] = None
    tenure_months: Optional[int] = None
    paid_installments: Optional[int] = None
    maturity_amount: Optional[float] = None
    maturity_date: Optional[date] = None
    status: Optional[str] = None


class RecurringDepositResponse(RecurringDepositBase):
    id: int
    rd_number: str
    paid_installments: int
    maturity_amount: float
    status: str
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)