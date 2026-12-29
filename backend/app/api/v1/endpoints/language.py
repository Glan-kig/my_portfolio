from typing import Any
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.session import get_db
from app.models import Language, User
from app.schemas.language import LanguageRead, LanguageCreate, LanguageUpdate

from app.api.deps import get_current_admin

router = APIRouter()


@router.get("", response_model=list[LanguageRead])
async def list_languages(
    db: AsyncSession = Depends(get_db)
) -> Any:
    result = await db.execute(select(Language))
    return result.scalars().all()


@router.post("", response_model=LanguageRead, status_code=status.HTTP_201_CREATED)
async def create_language(
    payload: LanguageCreate,
    current_admin: User = Depends(get_current_admin),
    db: AsyncSession = Depends(get_db),
) -> Any:
    
    lang = Language(
        **payload.model_dump(), 
        profile_id=current_admin.profile.id
    )
    db.add(lang)

    try:
        await db.commit()
    except IntegrityError:
        await db.rollback()
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT, 
            detail="Cette langue existe déjà."
        )
    await db.refresh(lang)

    return lang


@router.patch("/{language_id}", response_model=LanguageRead)
async def update_language(
    language_id: int,
    payload: LanguageUpdate,
    current_admin: User = Depends(get_current_admin),
    db: AsyncSession = Depends(get_db),
) -> Any:

    result = await db.execute(
        select(Language).where(
            Language.id == language_id, 
            Language.profile_id == current_admin.profile.id
        )
    )
    lang = result.scalar_one_or_none()

    if not lang:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, 
            detail="Langue introuvable."
        )
    
    for field, value in payload.model_dump(exclude_unset=True).items():
        setattr(lang, field, value)

    await db.commit()
    await db.refresh(lang)

    return lang


@router.delete("/{language_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_language(
    language_id: int,
    current_admin: User = Depends(get_current_admin),
    db: AsyncSession = Depends(get_db),
) -> None:

    result = await db.execute(
        select(Language).where(
            Language.id == language_id, 
            Language.profile_id == current_admin.profile.id
        )
    )
    lang = result.scalar_one_or_none()

    if not lang:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, 
            detail="Langue introuvable."
        )
    
    await db.delete(lang)
    await db.commit()