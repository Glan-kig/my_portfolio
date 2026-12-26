from typing import TYPE_CHECKING

from sqlalchemy import (
    ForeignKey,
    Index,
    String,
    UniqueConstraint,
)
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base

if TYPE_CHECKING:
    from app.models.profile import Profile


class Hobby(Base):
    __tablename__ = "hobbies"
    __table_args__ = (
        UniqueConstraint("profile_id", "name", name="uq_hobbies_profile_name"),
        Index("idx_hobbies_profile_id", "profile_id"),
    )

    id: Mapped[int] = mapped_column(primary_key=True)
    profile_id: Mapped[int] = mapped_column(
        ForeignKey("profiles.id", ondelete="CASCADE"), nullable=False
    )
    name: Mapped[str] = mapped_column(String(100), nullable=False)

    profile: Mapped["Profile"] = relationship(back_populates="hobbies")