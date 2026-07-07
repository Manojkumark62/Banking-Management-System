from datetime import date, datetime
from typing import Optional
from pydantic import BaseModel, ConfigDict


class CustomerKycBase(BaseModel):
    document_type: str
    document_number: str
    issue_date: Optional[date] = None
    expiry_date: Optional[date] = None
    remarks: Optional[str] = None


class CustomerKycCreate(CustomerKycBase):
    pass


class CustomerKycUpdate(BaseModel):
    document_type: Optional[str] = None
    document_number: Optional[str] = None
    issue_date: Optional[date] = None
    expiry_date: Optional[date] = None
    verified_by: Optional[int] = None
    verified_at: Optional[datetime] = None
    status: Optional[str] = None
    remarks: Optional[str] = None


class CustomerKycResponse(CustomerKycBase):
    id: int
    customer_id: int
    verified_by: Optional[int]
    verified_at: Optional[datetime]
    status: str
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)