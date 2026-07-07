from datetime import datetime
from typing import Optional
from pydantic import BaseModel, ConfigDict


class LoanTypeBase(BaseModel):
    loan_name: str
    description: Optional[str] = None
    interest_rate: float
    minimum_amount: float
    maximum_amount: float
    minimum_tenure: int
    maximum_tenure: int
    processing_fee: float


class LoanTypeCreate(LoanTypeBase):
    pass


class LoanTypeUpdate(BaseModel):
    loan_name: Optional[str] = None
    description: Optional[str] = None
    interest_rate: Optional[float] = None
    minimum_amount: Optional[float] = None
    maximum_amount: Optional[float] = None
    minimum_tenure: Optional[int] = None
    maximum_tenure: Optional[int] = None
    processing_fee: Optional[float] = None
    status: Optional[str] = None


class LoanTypeResponse(LoanTypeBase):
    id: int
    status: str
    created_at: datetime
    updated_at: datetime

    model_config = ConfigDict(from_attributes=True)