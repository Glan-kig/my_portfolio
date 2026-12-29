from typing import Any
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.session import get_db
from app.models import Experience, User
from app.schemas.experience import ExperienceRead, ExperienceCreate, ExperienceUpdate
from app.api.deps import get_current_admin


router = APIRouter()


@router.get("", response_model=list[ExperienceRead])
async def list_experiences(
    db: AsyncSession = Depends(get_db)
) -> Any:
    result = await db.execute(
        select(Experience).order_by(Experience.start_date.desc())
    )
    return result.scalars().all()


@router.post("", response_model=ExperienceRead, status_code=status.HTTP_201_CREATED)
async def create_experience(
    payload: ExperienceCreate,
    current_admin: User = Depends(get_current_admin),
    db: AsyncSession = Depends(get_db),
) -> Any:
    exp = Experience(
        **payload.model_dump(), 
        profile_id=current_admin.profile.id
    )
    db.add(exp)
    await db.commit()
    await db.refresh(exp)

    return exp


@router.patch("/{experience_id}", response_model=ExperienceRead)
async def update_experience(
    experience_id: int,
    payload: ExperienceUpdate,
    current_admin: User = Depends(get_current_admin),
    db: AsyncSession = Depends(get_db),
) -> Any:
    result = await db.execute(
        select(Experience).where(
            Experience.id == experience_id,
            Experience.profile_id == current_admin.profile.id,
        )
    )
    exp = result.scalar_one_or_none()

    if not exp:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, 
            detail="Expérience introuvable."
        )

    data = payload.model_dump(exclude_unset=True)
    new_start = data.get("start_date", exp.start_date)
    new_end = data.get("end_date", exp.end_date)
    if new_end and new_end < new_start:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_CONTENT,
            detail="end_date ne peut pas être antérieure à start_date.",
        )

    for field, value in data.items():
        setattr(exp, field, value)

    await db.commit()
    await db.refresh(exp)
    return exp


@router.delete("/{experience_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_experience(
    experience_id: int,
    current_admin: User = Depends(get_current_admin),
    db: AsyncSession = Depends(get_db),
) -> None:
    result = await db.execute(
        select(Experience).where(
            Experience.id == experience_id,
            Experience.profile_id == current_admin.profile.id,
        )
    )
    exp = result.scalar_one_or_none()
    if not exp:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, 
            detail="Expérience introuvable."
        )

    await db.delete(exp)
    await db.commit()