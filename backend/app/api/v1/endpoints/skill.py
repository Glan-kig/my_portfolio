from typing import Any
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.session import get_db
from app.models import Skill, User
from app.schemas.skill import SkillRead, SkillCreate, SkillUpdate

from app.api.deps import get_current_admin

router = APIRouter()

@router.get("", response_model=list[SkillRead])
async def list_skills(
    db: AsyncSession = Depends(get_db)
) -> Any:
    result = await db.execute(
        select(Skill).order_by(
            Skill.category, Skill.name
        ))
    return result.scalars().all()


@router.post("", response_model=SkillRead, status_code=status.HTTP_201_CREATED)
async def create_skill(
    payload: SkillCreate,
    current_admin: User = Depends(get_current_admin),
    db: AsyncSession = Depends(get_db),
) -> Any:
    skill = Skill(
        **payload.model_dump(), 
        profile_id=current_admin.profile.id
    )
    db.add(skill)
    try:
        await db.commit()
    except IntegrityError:
        await db.rollback()
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT, 
            detail="Cette compétence existe déjà."
        )
    await db.refresh(skill)
    return skill


@router.patch("/{skill_id}", response_model=SkillRead)
async def update_skill(
    skill_id: int,
    payload: SkillUpdate,
    current_admin: User = Depends(get_current_admin),
    db: AsyncSession = Depends(get_db),
) -> Any:
    result = await db.execute(
        select(Skill).where(Skill.id == skill_id, Skill.profile_id == current_admin.profile.id)
    )
    skill = result.scalar_one_or_none()

    if not skill:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, 
            detail="Compétence introuvable."
        )
    for field, value in payload.model_dump(exclude_unset=True).items():
        setattr(skill, field, value)

    await db.commit()
    await db.refresh(skill)
    return skill


@router.delete("/{skill_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_skill(
    skill_id: int,
    current_admin: User = Depends(get_current_admin),
    db: AsyncSession = Depends(get_db),
) -> None:
    result = await db.execute(
        select(Skill).where(Skill.id == skill_id, Skill.profile_id == current_admin.profile.id)
    )
    skill = result.scalar_one_or_none()
    if not skill:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, 
            detail="Compétence introuvable."
        )
    
    await db.delete(skill)
    await db.commit()