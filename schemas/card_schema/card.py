from datetime import date, datetime
from typing import Optional
from pydantic import BaseModel, ConfigDict


class CardBase(BaseModel):
    account_id: int
    card_type: str
    card_holder_name: str
    expiry_month: int
    expiry_year: int
    issue_date: date
    expiry_date: date
    is_contactless_enabled: bool = True


class CardCreate(CardBase):
    pass


class CardUpdate(BaseModel):
    card_holder_name: Optional[str] = None
    expiry_month: Optional[int] = None
    expiry_year: Optional[int] = None
    expiry_date: Optional[date] = None
    is_contactless_enabled: Optional[bool] = None
    status: Optional[str] = None


class CardResponse(CardBase):
    id: int
    card_number: str
    status: str
    created_at: datetime
    updated_at: datetime

    model_config = ConfigDict(from_attributes=True)