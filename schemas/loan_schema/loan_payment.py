from datetime import datetime
from typing import Optional
from pydantic import BaseModel, ConfigDict


class LoanPaymentBase(BaseModel):
    loan_id: int
    transaction_id: Optional[int] = None
    installment_number: int
    amount: float
    payment_mode: str
    remarks: Optional[str] = None


class LoanPaymentCreate(LoanPaymentBase):
    pass


class LoanPaymentUpdate(BaseModel):
    remarks: Optional[str] = None


class LoanPaymentResponse(LoanPaymentBase):
    id: int
    payment_reference: str
    payment_date: datetime
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)