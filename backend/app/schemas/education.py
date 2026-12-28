from datetime import date
from typing import Optional

from pydantic import BaseModel, Field, model_validator

from app.schemas.base import ORMBase


class EducationBase(BaseModel):
    institution: str = Field(max_length=150)
    degree: str = Field(max_length=150)
    field: Optional[str] = Field(default=None, max_length=150)
    start_date: date
    end_date: Optional[date] = None
    description: Optional[str] = None

    @model_validator(mode="after")
    def validate_dates(self) -> "EducationBase":
        if self.end_date and self.end_date < self.start_date:
            raise ValueError("end_date ne peut pas être antérieure à start_date")
        return self


class EducationCreate(EducationBase):
    pass


class EducationUpdate(BaseModel):
    institution: Optional[str] = Field(default=None, max_length=150)
    degree: Optional[str] = Field(default=None, max_length=150)
    field: Optional[str] = Field(default=None, max_length=150)
    start_date: Optional[date] = None
    end_date: Optional[date] = None
    description: Optional[str] = None


class EducationRead(EducationBase, ORMBase):
    id: int
    profile_id: int