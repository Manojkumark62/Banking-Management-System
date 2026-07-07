from datetime import date, datetime
from typing import Optional
from pydantic import BaseModel, ConfigDict


class ScheduledTransferBase(BaseModel):
    customer_id: int
    account_id: int
    beneficiary_id: int
    amount: float
    frequency: str
    next_run_date: date
    end_date: Optional[date] = None
    remarks: Optional[str] = None


class ScheduledTransferCreate(ScheduledTransferBase):
    pass


class ScheduledTransferUpdate(BaseModel):
    amount: Optional[float] = None
    frequency: Optional[str] = None
    next_run_date: Optional[date] = None
    end_date: Optional[date] = None
    remarks: Optional[str] = None
    status: Optional[str] = None


class ScheduledTransferResponse(ScheduledTransferBase):
    id: int
    status: str
    created_at: datetime
    updated_at: datetime

    model_config = ConfigDict(from_attributes=True)