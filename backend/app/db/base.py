import uuid
import enum
from datetime import datetime, timezone
from typing import Any

from sqlalchemy import DateTime, String, Enum as SQLEnum, Boolean
from sqlalchemy.orm import DeclarativeBase, declared_attr, Mapped, mapped_column


class SkillLevel(str, enum.Enum):
    beginner = "beginner"
    intermediate = "intermediate"
    advanced = "advanced"
    expert = "expert"


class Base(DeclarativeBase):
    pass