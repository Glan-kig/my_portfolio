from datetime import datetime

from pydantic import BaseModel, EmailStr, Field

from app.schemas.base import ORMBase



class LoginRequest(BaseModel):
    email: EmailStr
    password: str = Field(min_length=6)


class Token(BaseModel):
    access_token: str
    token_type: str = "bearer"


class UserRead(ORMBase):
    id: int
    username: str
    email: EmailStr
    is_active: bool
    created_at: datetime
    updated_at: datetime