from typing import Optional

from pydantic import BaseModel, Field

from app.schemas.base import ORMBase
from app.models.skill import SkillLevel


class LanguageBase(BaseModel):
    name: str = Field(max_length=80)
    level: SkillLevel = SkillLevel.intermediate


class LanguageCreate(LanguageBase):
    pass


class LanguageUpdate(BaseModel):
    name: Optional[str] = Field(default=None, max_length=80)
    level: Optional[str] = Field(default=None, max_length=50)


class LanguageRead(LanguageBase, ORMBase):
    id: int
    profile_id: int