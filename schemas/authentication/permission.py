from pydantic import BaseModel, ConfigDict
from typing import Optional


class PermissionBase(BaseModel):
    name: str
    description: Optional[str] = None


class PermissionCreate(PermissionBase):
    pass


class PermissionUpdate(BaseModel):
    name: Optional[str] = None
    description: Optional[str] = None
    status: Optional[str] = None


class PermissionResponse(PermissionBase):
    id: int
    status: str

    model_config = ConfigDict(from_attributes=True)