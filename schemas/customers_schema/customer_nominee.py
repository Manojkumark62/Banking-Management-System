from datetime import date, datetime
from typing import Optional
from pydantic import BaseModel, ConfigDict


class CustomerNomineeBase(BaseModel):
    nominee_name: str
    relationship_type: str
    date_of_birth: Optional[date] = None
    mobile: Optional[str] = None
    address: Optional[str] = None
    share_percentage: int = 100


class CustomerNomineeCreate(CustomerNomineeBase):
    customer_id: int


class CustomerNomineeUpdate(BaseModel):
    nominee_name: Optional[str] = None
    relationship_type: Optional[str] = None
    date_of_birth: Optional[date] = None
    mobile: Optional[str] = None
    address: Optional[str] = None
    share_percentage: Optional[int] = None
    status: Optional[str] = None


class CustomerNomineeResponse(CustomerNomineeBase):
    id: int
    customer_id: int
    status: str
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)