from datetime import datetime
from typing import Optional

from pydantic import BaseModel, EmailStr, Field

from app.schemas.base import ORMBase


class ContactCreate(BaseModel):
    sender_name: str = Field(min_length=2, max_length=150)
    sender_email: EmailStr
    subject: Optional[str] = Field(default=None, max_length=200)
    message: str = Field(min_length=10, max_length=3000)


class ContactUpdate(BaseModel):
    is_read: bool


class ContactRead(ORMBase):
    id: int
    profile_id: int
    sender_name: str
    sender_email: EmailStr
    subject: Optional[str] = None
    message: str
    is_read: bool
    created_at: datetime