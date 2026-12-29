from typing import Any
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.session import get_db
from app.models import Hobby, User
from app.schemas.hobby import HobbyRead, HobbyCreate, HobbyUpdate

from app.api.deps import get_current_admin

router = APIRouter()


@router.get("", response_model=list[HobbyRead])
async def list_hobbies(
    db: AsyncSession = Depends(get_db)
) -> Any:
    result = await db.execute(select(Hobby))
    return result.scalars().all()


@router.post("", response_model=HobbyRead, status_code=status.HTTP_201_CREATED)
async def create_hobby(
    payload: HobbyCreate,
    current_admin: User = Depends(get_current_admin),
    db: AsyncSession = Depends(get_db),
) -> Any:

    hobby = Hobby(
        **payload.model_dump(), 
        profile_id=current_admin.profile.id
    )
    db.add(hobby)

    try:
        await db.commit()
    except IntegrityError:
        await db.rollback()
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT, 
            detail="Ce hobby existe déjà."
        )
    await db.refresh(hobby)

    return hobby


@router.patch("/{hobby_id}", response_model=HobbyRead)
async def update_hobby(
    hobby_id: int,
    payload: HobbyUpdate,
    current_admin: User = Depends(get_current_admin),
    db: AsyncSession = Depends(get_db),
) -> Any:

    result = await db.execute(
        select(Hobby).where(
            Hobby.id == hobby_id, 
            Hobby.profile_id == current_admin.profile.id
        )
    )
    hobby = result.scalar_one_or_none()

    if not hobby:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, 
            detail="Hobby introuvable."
        )
    
    for field, value in payload.model_dump(exclude_unset=True).items():
        setattr(hobby, field, value)

    await db.commit()
    await db.refresh(hobby)

    return hobby


@router.delete("/{hobby_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_hobby(
    hobby_id: int,
    current_admin: User = Depends(get_current_admin),
    db: AsyncSession = Depends(get_db),
) -> None:

    result = await db.execute(
        select(Hobby).where(
            Hobby.id == hobby_id,
            Hobby.profile_id == current_admin.profile.id
        )
    )
    hobby = result.scalar_one_or_none()

    if not hobby:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, 
            detail="Hobby introuvable."
        )
    
    await db.delete(hobby)
    await db.commit()