from datetime import date, datetime
from typing import Optional
from pydantic import BaseModel, ConfigDict


class AccountBase(BaseModel):
    customer_id: int
    branch_id: int
    account_type_id: int
    currency: str = "INR"
    minimum_balance: float = 0


class AccountCreate(AccountBase):
    opening_balance: float


class AccountUpdate(BaseModel):
    branch_id: Optional[int] = None
    account_type_id: Optional[int] = None
    minimum_balance: Optional[float] = None
    available_balance: Optional[float] = None
    status: Optional[str] = None
    closed_date: Optional[date] = None


class AccountResponse(AccountBase):
    id: int
    account_number: str
    balance: float
    available_balance: float
    status: str
    opened_date: date
    closed_date: Optional[date]
    created_at: datetime
    updated_at: datetime

    model_config = ConfigDict(from_attributes=True)