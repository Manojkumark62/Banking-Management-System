from datetime import datetime
from typing import Optional
from pydantic import BaseModel, ConfigDict


class CustomerAddressBase(BaseModel):
    address_type: str
    address_line1: str
    address_line2: Optional[str] = None
    city: str
    district: Optional[str] = None
    state: str
    country: str
    postal_code: str
    is_primary: bool = False


class CustomerAddressCreate(CustomerAddressBase):
    customer_id: int


class CustomerAddressUpdate(BaseModel):
    address_type: Optional[str] = None
    address_line1: Optional[str] = None
    address_line2: Optional[str] = None
    city: Optional[str] = None
    district: Optional[str] = None
    state: Optional[str] = None
    country: Optional[str] = None
    postal_code: Optional[str] = None
    is_primary: Optional[bool] = None


class CustomerAddressResponse(CustomerAddressBase):
    id: int
    customer_id: int
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)