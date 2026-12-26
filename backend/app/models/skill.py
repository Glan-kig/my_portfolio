from typing import Optional, TYPE_CHECKING

from sqlalchemy import (
    Enum,
    ForeignKey,
    Index,
    String,
    UniqueConstraint,
)
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base, project_skills, SkillLevel

if TYPE_CHECKING:
    from app.models.profile import Profile
    from app.models.project import Project


class Skill(Base):
    __tablename__ = "skills"
    __table_args__ = (
        UniqueConstraint("profile_id", "name", name="uq_skills_profile_name"),
        Index("idx_skills_profile_id", "profile_id"),
    )

    id: Mapped[int] = mapped_column(primary_key=True)
    profile_id: Mapped[int] = mapped_column(
        ForeignKey("profiles.id", ondelete="CASCADE"), nullable=False
    )
    name: Mapped[str] = mapped_column(String(100), nullable=False)
    category: Mapped[Optional[str]] = mapped_column(String(50))
    level: Mapped[SkillLevel] = mapped_column(
        Enum(SkillLevel, name="skill_level"),
        default=SkillLevel.intermediate,
        nullable=False,
    )

    profile: Mapped["Profile"] = relationship(back_populates="skills")
    projects: Mapped[list["Project"]] = relationship(
        secondary=project_skills, back_populates="skills"
    )