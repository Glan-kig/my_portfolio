from datetime import date, datetime
from typing import Optional

from pydantic import BaseModel, Field, model_validator

from app.schemas.base import ORMBase
from app.models.experience import ExperienceType


class ExperienceBase(BaseModel):
    company_name: str = Field(max_length=150)
    role: str = Field(max_length=150)
    type: ExperienceType = ExperienceType.internship
    location: Optional[str] = Field(default=None, max_length=150)
    start_date: date
    end_date: Optional[date] = None
    description: Optional[str] = None

    @model_validator(mode="after")
    def validate_dates(self) -> "ExperienceBase":
        if self.end_date and self.end_date < self.start_date:
            raise ValueError("end_date ne peut pas être antérieure à start_date")
        return self


class ExperienceCreate(ExperienceBase):
    pass


class ExperienceUpdate(BaseModel):
    company_name: Optional[str] = Field(default=None, max_length=150)
    role: Optional[str] = Field(default=None, max_length=150)
    type: Optional[ExperienceType] = None
    location: Optional[str] = Field(default=None, max_length=150)
    start_date: Optional[date] = None
    end_date: Optional[date] = None
    description: Optional[str] = None


class ExperienceRead(ExperienceBase, ORMBase):
    id: int
    profile_id: int
    created_at: datetime
    updated_at: datetime