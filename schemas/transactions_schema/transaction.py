from datetime import datetime
from typing import Optional
from pydantic import BaseModel, ConfigDict


class TransactionBase(BaseModel):
    account_id: int
    from_account_id: Optional[int] = None
    to_account_id: Optional[int] = None
    transaction_type: str
    transaction_mode: str
    amount: float
    remarks: Optional[str] = None


class TransactionCreate(TransactionBase):
    pass


class TransactionUpdate(BaseModel):
    status: Optional[str] = None
    remarks: Optional[str] = None


class TransactionResponse(TransactionBase):
    id: int
    transaction_reference: str
    charges: float
    opening_balance: float
    closing_balance: float
    status: str
    transaction_date: datetime
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)