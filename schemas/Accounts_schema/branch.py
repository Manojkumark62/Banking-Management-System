from datetime import datetime
from typing import Optional
from pydantic import BaseModel, ConfigDict, EmailStr


class BranchBase(BaseModel):
    branch_code: str
    branch_name: str
    ifsc_code: str
    address: str
    city: str
    state: str
    country: str
    postal_code: str
    phone: Optional[str] = None
    email: Optional[EmailStr] = None


class BranchCreate(BranchBase):
    pass


class BranchUpdate(BaseModel):
    branch_code: Optional[str] = None
    branch_name: Optional[str] = None
    ifsc_code: Optional[str] = None
    address: Optional[str] = None
    city: Optional[str] = None
    state: Optional[str] = None
    country: Optional[str] = None
    postal_code: Optional[str] = None
    phone: Optional[str] = None
    email: Optional[EmailStr] = None
    status: Optional[str] = None


class BranchResponse(BranchBase):
    id: int
    status: str
    created_at: datetime
    updated_at: datetime

    model_config = ConfigDict(from_attributes=True)