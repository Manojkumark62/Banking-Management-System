from datetime import datetime
from typing import Optional
from pydantic import BaseModel, ConfigDict


class BeneficiaryBase(BaseModel):
    customer_id: int
    account_id: int
    beneficiary_name: str
    nickname: Optional[str] = None
    beneficiary_account_number: str
    bank_name: str
    branch_name: Optional[str] = None
    ifsc_code: str


class BeneficiaryCreate(BeneficiaryBase):
    pass


class BeneficiaryUpdate(BaseModel):
    beneficiary_name: Optional[str] = None
    nickname: Optional[str] = None
    beneficiary_account_number: Optional[str] = None
    bank_name: Optional[str] = None
    branch_name: Optional[str] = None
    ifsc_code: Optional[str] = None
    status: Optional[str] = None


class BeneficiaryResponse(BeneficiaryBase):
    id: int
    status: str
    created_at: datetime
    updated_at: datetime

    model_config = ConfigDict(from_attributes=True)