from typing import Optional

from pydantic import BaseModel, Field

from app.schemas.base import ORMBase



class HobbyBase(BaseModel):
    name: str = Field(max_length=100)


class HobbyCreate(HobbyBase):
    pass


class HobbyUpdate(BaseModel):
    name: Optional[str] = Field(default=None, max_length=100)


class HobbyRead(HobbyBase, ORMBase):
    id: int
    profile_id: int