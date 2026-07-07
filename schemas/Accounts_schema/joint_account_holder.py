from datetime import datetime
from typing import Optional
from pydantic import BaseModel, ConfigDict


class JointAccountHolderBase(BaseModel):
    account_id: int
    customer_id: int
    holder_type: str = "JOINT"


class JointAccountHolderCreate(JointAccountHolderBase):
    pass


class JointAccountHolderUpdate(BaseModel):
    holder_type: Optional[str] = None


class JointAccountHolderResponse(JointAccountHolderBase):
    id: int
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)