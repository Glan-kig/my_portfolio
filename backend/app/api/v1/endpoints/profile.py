from typing import Any
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import select
from sqlalchemy.orm import selectinload
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.session import get_db

from app.models.profile import Profile
from app.models.project import Project
from app.models.user import User

from app.schemas.profile import PortfolioPublicRead, ProfileRead, ProfileUpdate

from app.api.deps import get_current_admin

router = APIRouter()


@router.get("/portfolio", response_model=PortfolioPublicRead, summary="Recupère toutes les informations constituant le portfolio.")
async def get_public_portfolio(
    db: AsyncSession = Depends(get_db)
) -> Any:

    result = await db.execute(
        select(Profile).options(
            selectinload(Profile.experiences),
            selectinload(Profile.projects).selectinload(Project.skills),
            selectinload(Profile.skills),
            selectinload(Profile.languages),
            selectinload(Profile.hobbies),
            selectinload(Profile.educations),
            selectinload(Profile.certifications),
        )
    )
    profile = result.scalar_one_or_none()

    if not profile:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Profil introuvable.",
        )
    return profile


@router.patch("/profile", response_model=ProfileRead, summary="Mise à jour du profil.")
async def update_profile(
    payload: ProfileUpdate,
    current_admin: User = Depends(get_current_admin),
    db: AsyncSession = Depends(get_db),
) -> Any:

    profile = current_admin.profile
    if not profile:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Profil admin introuvable.",
        )

    for field, value in payload.model_dump(mode="json", exclude_unset=True).items():
        setattr(profile, field, value)

    await db.commit()
    await db.refresh(profile)
    return profile