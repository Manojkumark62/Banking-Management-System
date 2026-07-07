from datetime import datetime
from typing import Optional
from pydantic import BaseModel, ConfigDict


class CardLimitBase(BaseModel):
    card_id: int
    atm_limit: float
    pos_limit: float
    online_limit: float
    international_limit: float
    daily_transaction_limit: int


class CardLimitCreate(CardLimitBase):
    pass


class CardLimitUpdate(BaseModel):
    atm_limit: Optional[float] = None
    pos_limit: Optional[float] = None
    online_limit: Optional[float] = None
    international_limit: Optional[float] = None
    daily_transaction_limit: Optional[int] = None


class CardLimitResponse(CardLimitBase):
    id: int
    created_at: datetime
    updated_at: datetime

    model_config = ConfigDict(from_attributes=True)