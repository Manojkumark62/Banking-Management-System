from datetime import datetime
from typing import Optional
from pydantic import BaseModel, ConfigDict


class CustomerDocumentBase(BaseModel):
    document_type: str
    file_name: str
    file_path: str
    file_size: Optional[int] = None
    mime_type: Optional[str] = None


class CustomerDocumentCreate(CustomerDocumentBase):
    uploaded_by: Optional[int] = None


class CustomerDocumentUpdate(BaseModel):
    document_type: Optional[str] = None
    file_name: Optional[str] = None
    file_path: Optional[str] = None
    file_size: Optional[int] = None
    mime_type: Optional[str] = None
    status: Optional[str] = None


class CustomerDocumentResponse(CustomerDocumentBase):
    id: int
    customer_id: int
    uploaded_by: Optional[int]
    status: str
    uploaded_at: datetime

    model_config = ConfigDict(from_attributes=True)