from datetime import datetime
from typing import Optional

from pydantic import BaseModel, Field, HttpUrl

from app.schemas.base import ORMBase
from app.schemas.skill import SkillRead


class ProjectBase(BaseModel):
    name: str = Field(max_length=150)
    slug: str = Field(max_length=160)
    description: str
    experience_id: Optional[int] = None
    image_url: Optional[HttpUrl] = None
    url_github: Optional[HttpUrl] = None
    url_deploy: Optional[HttpUrl] = None
    is_featured: bool = False


class ProjectCreate(ProjectBase):
    skill_ids: list[int] = Field(default_factory=list)


class ProjectUpdate(BaseModel):
    name: Optional[str] = Field(default=None, max_length=150)
    slug: Optional[str] = Field(default=None, max_length=160)
    description: Optional[str] = None
    experience_id: Optional[int] = None
    image_url: Optional[HttpUrl] = None
    url_github: Optional[HttpUrl] = None
    url_deploy: Optional[HttpUrl] = None
    is_featured: Optional[bool] = None
    skill_ids: Optional[list[int]] = None


class ProjectRead(ProjectBase, ORMBase):
    id: int
    profile_id: int
    skills: list[SkillRead] = Field(default_factory=list)
    created_at: datetime
    updated_at: datetime