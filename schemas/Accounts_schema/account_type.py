from datetime import datetime
from typing import Optional
from pydantic import BaseModel, ConfigDict


class AccountTypeBase(BaseModel):
    account_name: str
    minimum_balance: float
    interest_rate: float
    withdrawal_limit: float


class AccountTypeCreate(AccountTypeBase):
    pass


class AccountTypeUpdate(BaseModel):
    account_name: Optional[str] = None
    minimum_balance: Optional[float] = None
    interest_rate: Optional[float] = None
    withdrawal_limit: Optional[float] = None
    status: Optional[str] = None


class AccountTypeResponse(AccountTypeBase):
    id: int
    status: str
    created_at: datetime
    updated_at: datetime

    model_config = ConfigDict(from_attributes=True)