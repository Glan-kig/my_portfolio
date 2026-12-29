from typing import Any
from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.session import get_db
from app.models import Contact, User, Profile
from app.schemas.contact import ContactCreate, ContactRead, ContactUpdate

from app.api.deps import get_current_admin

router = APIRouter()


@router.post("", response_model=ContactRead, status_code=status.HTTP_201_CREATED)
async def send_contact_message(
    payload: ContactCreate, 
    db: AsyncSession = Depends(get_db)
) -> Any:
    result = await db.execute(select(Profile))
    profile = result.scalar_one_or_none()
    if not profile:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, 
            detail="Profil introuvable."
        )

    message = Contact(
        **payload.model_dump(), 
        profile_id=profile.id
    )
    db.add(message)
    await db.commit()
    await db.refresh(message)
    return message


@router.get("", response_model=list[ContactRead])
async def list_contacts(
    unread_only: bool = Query(default=False),
    current_admin: User = Depends(get_current_admin),
    db: AsyncSession = Depends(get_db),
):
    stmt = select(Contact).where(Contact.profile_id == current_admin.profile.id)
    if unread_only:
        stmt = stmt.where(Contact.is_read.is_(False))
    result = await db.execute(stmt.order_by(Contact.created_at.desc()))
    return result.scalars().all()


@router.patch("/{contact_id}", response_model=ContactRead)
async def mark_contact_read(
    contact_id: int,
    payload: ContactUpdate,
    current_admin: User = Depends(get_current_admin),
    db: AsyncSession = Depends(get_db),
):
    result = await db.execute(
        select(Contact).where(
            Contact.id == contact_id,
            Contact.profile_id == current_admin.profile.id,
        )
    )
    contact = result.scalar_one_or_none()
    if not contact:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, 
            detail="Message introuvable."
        )

    contact.is_read = payload.is_read
    await db.commit()
    await db.refresh(contact)
    return contact


@router.delete("/{contact_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_contact(
    contact_id: int,
    current_admin: User = Depends(get_current_admin),
    db: AsyncSession = Depends(get_db),
) -> None:
    result = await db.execute(
        select(Contact).where(
            Contact.id == contact_id,
            Contact.profile_id == current_admin.profile.id,
        )
    )
    contact = result.scalar_one_or_none()

    if not contact:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, 
            detail="Message introuvable."
        )

    await db.delete(contact)
    await db.commit()