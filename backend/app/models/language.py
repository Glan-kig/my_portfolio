from typing import TYPE_CHECKING

from sqlalchemy import (
    Enum,
    ForeignKey,
    Index,
    String,
    UniqueConstraint,
)
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base, SkillLevel

if TYPE_CHECKING:
    from app.models.profile import Profile


class Language(Base):
    __tablename__ = "languages"
    __table_args__ = (
        UniqueConstraint("profile_id", "name", name="uq_languages_profile_name"),
        Index("idx_languages_profile_id", "profile_id"),
    )

    id: Mapped[int] = mapped_column(primary_key=True)
    profile_id: Mapped[int] = mapped_column(
        ForeignKey("profiles.id", ondelete="CASCADE"), nullable=False
    )
    name: Mapped[str] = mapped_column(String(80), nullable=False)
    level: Mapped[SkillLevel] = mapped_column(
        Enum(SkillLevel, name="skill_level"),
        default=SkillLevel.intermediate,
        nullable=False,
    )

    profile: Mapped["Profile"] = relationship(back_populates="languages")