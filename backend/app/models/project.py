from datetime import datetime
from typing import Optional, TYPE_CHECKING

from sqlalchemy import (
    Boolean,
    DateTime,
    ForeignKey,
    Index,
    String,
    Text,
    func,
)
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base, project_skills

if TYPE_CHECKING:
    from app.models.profile import Profile
    from app.models.experience import Experience
    from app.models.skill import Skill


class Project(Base):
    __tablename__ = "projects"
    __table_args__ = (
        Index("idx_projects_profile_id", "profile_id"),
        Index("idx_projects_experience_id", "experience_id"),
        Index("idx_projects_is_featured", "is_featured"),
    )

    id: Mapped[int] = mapped_column(primary_key=True)
    profile_id: Mapped[int] = mapped_column(
        ForeignKey("profiles.id", ondelete="CASCADE"), nullable=False
    )
    experience_id: Mapped[Optional[int]] = mapped_column(
        ForeignKey("experiences.id", ondelete="SET NULL")
    )
    name: Mapped[str] = mapped_column(String(150), nullable=False)
    slug: Mapped[str] = mapped_column(String(160), unique=True, nullable=False)
    description: Mapped[str] = mapped_column(Text, nullable=False)
    image_url: Mapped[Optional[str]] = mapped_column(String(500))
    url_github: Mapped[Optional[str]] = mapped_column(String(500))
    url_deploy: Mapped[Optional[str]] = mapped_column(String(500))
    is_featured: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), nullable=False
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        onupdate=func.now(),
        nullable=False,
    )

    profile: Mapped["Profile"] = relationship(back_populates="projects")
    experience: Mapped[Optional["Experience"]] = relationship(back_populates="projects")
    skills: Mapped[list["Skill"]] = relationship(
        secondary=project_skills, back_populates="projects"
    )