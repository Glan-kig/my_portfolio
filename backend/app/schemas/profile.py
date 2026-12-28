from datetime import datetime
from typing import Optional

from pydantic import BaseModel, EmailStr, Field, HttpUrl

from app.schemas.base import ORMBase
from app.schemas.skill import SkillRead
from app.schemas.experience import ExperienceRead
from app.schemas.language import LanguageRead
from app.schemas.education import EducationRead
from app.schemas.project import ProjectRead
from app.schemas.hobby import HobbyRead
from app.schemas.certification import CertificationRead


class ProfileBase(BaseModel):
    first_name: str = Field(max_length=100)
    last_name: str = Field(max_length=100)
    title: Optional[str] = Field(default=None, max_length=150)
    bio: Optional[str] = None
    contact_email: Optional[EmailStr] = None
    location: Optional[str] = Field(default=None, max_length=150)
    avatar_url: Optional[HttpUrl] = None
    cv_url: Optional[HttpUrl] = None
    url_github: Optional[HttpUrl] = None
    url_linkedin: Optional[HttpUrl] = None


class ProfileUpdate(BaseModel):
    first_name: Optional[str] = Field(default=None, max_length=100)
    last_name: Optional[str] = Field(default=None, max_length=100)
    title: Optional[str] = Field(default=None, max_length=150)
    bio: Optional[str] = None
    contact_email: Optional[EmailStr] = None
    location: Optional[str] = Field(default=None, max_length=150)
    avatar_url: Optional[HttpUrl] = None
    cv_url: Optional[HttpUrl] = None
    url_github: Optional[HttpUrl] = None
    url_linkedin: Optional[HttpUrl] = None


class ProfileRead(ProfileBase, ORMBase):
    id: int
    updated_at: datetime


# Schéma global pratique pour charger tout le portfolio en 1 seul appel côté React
class PortfolioPublicRead(ProfileRead):
    experiences: list[ExperienceRead] = Field(default_factory=list)
    projects: list[ProjectRead] = Field(default_factory=list)
    skills: list[SkillRead] = Field(default_factory=list)
    languages: list[LanguageRead] = Field(default_factory=list)
    hobbies: list[HobbyRead] = Field(default_factory=list)
    educations: list[EducationRead] = Field(default_factory=list)
    certifications: list[CertificationRead] = Field(default_factory=list)