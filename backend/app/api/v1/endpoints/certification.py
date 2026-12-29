from typing import Any
from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.session import get_db
from app.models import Certification, User, Profile
from app.schemas.certification import CertificationRead, CertificationCreate, CertificationUpdate

from app.api.deps import get_current_admin

router = APIRouter()


@router.get("", response_model=list[CertificationRead])
async def list_certifications(
    db: AsyncSession = Depends(get_db)
) -> Any:
    result = await db.execute(
        select(Certification).order_by(Certification.issue_date.desc())
    )
    return result.scalars().all()


@router.post("", response_model=CertificationRead, status_code=status.HTTP_201_CREATED)
async def create_certification(
    payload: CertificationCreate,
    current_admin: User = Depends(get_current_admin),
    db: AsyncSession = Depends(get_db),
) -> Any:
    data = payload.model_dump(mode="python", exclude_unset=True)
    for field in ("credential_url", "file_url"):
        value = data.get(field)
        if value is not None:
            data[field] = str(value)

    cert = Certification(
        **data, 
        profile_id=current_admin.profile.id
    )
    db.add(cert)
    await db.commit()
    await db.refresh(cert)
    return cert


@router.patch("/{certification_id}", response_model=CertificationRead)
async def update_certification(
    certification_id: int,
    payload: CertificationUpdate,
    current_admin: User = Depends(get_current_admin),
    db: AsyncSession = Depends(get_db),
) -> Any:
    result = await db.execute(
        select(Certification).where(
            Certification.id == certification_id,
            Certification.profile_id == current_admin.profile.id,
        )
    )
    cert = result.scalar_one_or_none()

    if not cert:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, 
            detail="Certification introuvable."
        )

    data = payload.model_dump(mode="python", exclude_unset=True)
    for field in ("credential_url", "file_url"):
        value = data.get(field)
        if value is not None:
            data[field] = str(value)
    new_issue = data.get("issue_date", cert.issue_date)
    new_exp = data.get("expiration_date", cert.expiration_date)
    if new_exp and new_exp < new_issue:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_CONTENT,
            detail="expiration_date ne peut pas être antérieure à issue_date.",
        )

    for field, value in data.items():
        setattr(cert, field, value)

    await db.commit()
    await db.refresh(cert)
    return cert


@router.delete("/{certification_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_certification(
    certification_id: int,
    current_admin: User = Depends(get_current_admin),
    db: AsyncSession = Depends(get_db),
) -> None:
    result = await db.execute(
        select(Certification).where(
            Certification.id == certification_id,
            Certification.profile_id == current_admin.profile.id,
        )
    )
    cert = result.scalar_one_or_none()

    if not cert:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, 
            detail="Certification introuvable."
        )
    await db.delete(cert)
    await db.commit()