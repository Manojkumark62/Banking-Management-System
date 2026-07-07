from datetime import date, datetime
from typing import Optional
from pydantic import BaseModel, ConfigDict, EmailStr


class CustomerBase(BaseModel):
    first_name: str
    middle_name: Optional[str] = None
    last_name: str
    gender: str
    date_of_birth: date
    marital_status: Optional[str] = None
    email: EmailStr
    mobile: str
    occupation: Optional[str] = None
    annual_income: Optional[str] = None
    nationality: Optional[str] = None


class CustomerCreate(CustomerBase):
    user_id: int | None = None


class CustomerUpdate(BaseModel):
    first_name: Optional[str] = None
    middle_name: Optional[str] = None
    last_name: Optional[str] = None
    gender: Optional[str] = None
    date_of_birth: Optional[date] = None
    marital_status: Optional[str] = None
    email: Optional[EmailStr] = None
    mobile: Optional[str] = None
    occupation: Optional[str] = None
    annual_income: Optional[str] = None
    nationality: Optional[str] = None
    kyc_status: Optional[str] = None
    status: Optional[str] = None


class CustomerResponse(CustomerBase):
    id: int
    user_id: int
    customer_number: str
    kyc_status: str
    status: str
    created_at: datetime
    updated_at: datetime

    model_config = ConfigDict(from_attributes=True)