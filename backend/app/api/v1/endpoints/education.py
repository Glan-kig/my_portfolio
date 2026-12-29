from typing import Any
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.session import get_db
from app.models import Education, User
from app.schemas.education import EducationRead, EducationCreate, EducationUpdate

from app.api.deps import get_current_admin

router = APIRouter()


@router.get("", response_model=list[EducationRead])
async def list_educations(
    db: AsyncSession = Depends(get_db)
) -> Any:
    result = await db.execute(
        select(Education).order_by(Education.start_date.desc())
    )
    return result.scalars().all()


@router.post("", response_model=EducationRead, status_code=status.HTTP_201_CREATED)
async def create_education(
    payload: EducationCreate,
    current_admin: User = Depends(get_current_admin),
    db: AsyncSession = Depends(get_db),
) -> Any:
    edu = Education(
        **payload.model_dump(), 
        profile_id=current_admin.profile.id
    )
    db.add(edu)
    try:
        await db.commit()
    except IntegrityError:
        await db.rollback()
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Cette formation existe déjà"
        )
    await db.refresh(edu)
    return edu


@router.patch("/{education_id}", response_model=EducationRead)
async def update_education(
    education_id: int,
    payload: EducationUpdate,
    current_admin: User = Depends(get_current_admin),
    db: AsyncSession = Depends(get_db),
) -> Any:
    result = await db.execute(
        select(Education).where(
            Education.id == education_id, 
            Education.profile_id == current_admin.profile.id
        )
    )
    edu = result.scalar_one_or_none()

    if not edu:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, 
            detail="Formation introuvable."
        )

    data = payload.model_dump(exclude_unset=True)
    new_start = data.get("start_date", edu.start_date)
    new_end = data.get("end_date", edu.end_date)
    if new_end and new_end < new_start:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_CONTENT,
            detail="end_date ne peut pas être antérieure à start_date.",
        )

    for field, value in data.items():
        setattr(edu, field, value)

    await db.commit()
    await db.refresh(edu)
    return edu


@router.delete("/{education_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_education(
    education_id: int,
    current_admin: User = Depends(get_current_admin),
    db: AsyncSession = Depends(get_db),
) -> None:
    result = await db.execute(
        select(Education).where(
            Education.id == education_id, 
            Education.profile_id == current_admin.profile.id
        )
    )
    edu = result.scalar_one_or_none()

    if not edu:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, 
            detail="Formation introuvable."
        )
    await db.delete(edu)
    await db.commit()