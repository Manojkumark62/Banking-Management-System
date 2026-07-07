from datetime import date, datetime
from typing import Optional
from pydantic import BaseModel, ConfigDict


class FixedDepositBase(BaseModel):
    account_id: int
    deposit_amount: float
    interest_rate: float
    tenure_months: int
    start_date: date
    maturity_date: date


class FixedDepositCreate(FixedDepositBase):
    pass


class FixedDepositUpdate(BaseModel):
    interest_rate: Optional[float] = None
    tenure_months: Optional[int] = None
    maturity_amount: Optional[float] = None
    maturity_date: Optional[date] = None
    status: Optional[str] = None


class FixedDepositResponse(FixedDepositBase):
    id: int
    fd_number: str
    maturity_amount: float
    status: str
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)