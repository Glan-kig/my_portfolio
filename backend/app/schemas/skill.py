from typing import Optional

from pydantic import BaseModel, Field

from app.schemas.base import ORMBase
from app.models.skill import SkillLevel


class SkillBase(BaseModel):
    name: str = Field(max_length=100)
    category: Optional[str] = Field(default=None, max_length=50)
    level: SkillLevel = SkillLevel.intermediate


class SkillCreate(SkillBase):
    pass


class SkillUpdate(BaseModel):
    name: Optional[str] = Field(default=None, max_length=100)
    category: Optional[str] = Field(default=None, max_length=50)
    level: Optional[SkillLevel] = None


class SkillRead(SkillBase, ORMBase):
    id: int
    profile_id: int