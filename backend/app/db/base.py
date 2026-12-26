import enum

from sqlalchemy import (
    Column,
    ForeignKey,
    Table,
)

from sqlalchemy.orm import DeclarativeBase


class SkillLevel(str, enum.Enum):
    beginner = "beginner"
    intermediate = "intermediate"
    advanced = "advanced"
    expert = "expert"


class Base(DeclarativeBase):
    pass


# Table d'association Many-to-Many : Projects <-> Skills

project_skills = Table(
    "project_skills",
    Base.metadata,
    Column(
        "project_id",
        ForeignKey("projects.id", ondelete="CASCADE"),
        primary_key=True,
    ),
    Column(
        "skill_id",
        ForeignKey("skills.id", ondelete="CASCADE"),
        primary_key=True,
    ),
)