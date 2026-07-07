from datetime import date, datetime
from typing import Optional
from pydantic import BaseModel, ConfigDict


class LoanRepaymentScheduleBase(BaseModel):
    loan_id: int
    installment_number: int
    due_date: date
    principal_amount: float
    interest_amount: float
    emi_amount: float
    pending_amount: float


class LoanRepaymentScheduleCreate(LoanRepaymentScheduleBase):
    pass


class LoanRepaymentScheduleUpdate(BaseModel):
    paid_amount: Optional[float] = None
    pending_amount: Optional[float] = None
    status: Optional[str] = None


class LoanRepaymentScheduleResponse(LoanRepaymentScheduleBase):
    id: int
    paid_amount: float
    status: str
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)