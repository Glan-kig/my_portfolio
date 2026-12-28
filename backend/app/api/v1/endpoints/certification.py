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
    return await db.execute(
        select(Certification).order_by(Certification.issue_date.desc())
    ).scalars().all()


@router.post("", response_model=CertificationRead, status_code=status.HTTP_201_CREATED)
async def create_certification(
    payload: CertificationCreate,
    current_admin: User = Depends(get_current_admin),
    db: AsyncSession = Depends(get_db),
) -> Any:
    cert = Certification(
        **payload.model_dump(mode="json"),
        profile_id=current_admin.profile.id,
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
    cert = await db.execute(
        select(Certification).where(
            Certification.id == certification_id,
            Certification.profile_id == current_admin.profile.id,
        )
    ).scalar_one_or_none()

    if not cert:
        raise HTTPException(
            status_code=404, 
            detail="Certification introuvable."
        )

    data = payload.model_dump(mode="json", exclude_unset=True)
    new_issue = data.get("issue_date", cert.issue_date)
    new_exp = data.get("expiration_date", cert.expiration_date)
    if new_exp and new_exp < new_issue:
        raise HTTPException(
            status_code=422,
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
    cert = await db.execute(
        select(Certification).where(
            Certification.id == certification_id,
            Certification.profile_id == current_admin.profile.id,
        )
    ).scalar_one_or_none()

    if not cert:
        raise HTTPException(
            status_code=404, 
            detail="Certification introuvable."
        )
    await db.delete(cert)
    await db.commit()