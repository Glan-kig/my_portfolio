from datetime import date
from typing import Optional

from pydantic import BaseModel, Field, model_validator, HttpUrl

from app.schemas.base import ORMBase


class CertificationBase(BaseModel):
    name: str = Field(max_length=150)
    issuer: str = Field(max_length=150)
    issue_date: date
    expiration_date: Optional[date] = None
    credential_id: Optional[str] = Field(default=None, max_length=100)
    credential_url: Optional[HttpUrl] = None
    file_url: Optional[HttpUrl] = None

    @model_validator(mode="after")
    def validate_dates(self) -> "CertificationBase":
        if self.expiration_date and self.expiration_date < self.issue_date:
            raise ValueError("expiration_date ne peut pas être antérieure à issue_date")
        return self


class CertificationCreate(CertificationBase):
    pass


class CertificationUpdate(BaseModel):
    name: Optional[str] = Field(default=None, max_length=150)
    issuer: Optional[str] = Field(default=None, max_length=150)
    issue_date: Optional[date] = None
    expiration_date: Optional[date] = None
    credential_id: Optional[str] = Field(default=None, max_length=100)
    credential_url: Optional[HttpUrl] = None
    file_url: Optional[HttpUrl] = None


class CertificationRead(CertificationBase, ORMBase):
    id: int
    profile_id: int