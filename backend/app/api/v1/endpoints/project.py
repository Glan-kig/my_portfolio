from typing import Any
from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy import select
from sqlalchemy.orm import selectinload
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.session import get_db
from app.models import Experience, Project, Skill, User
from app.schemas.project import ProjectCreate, ProjectRead, ProjectUpdate
from app.api.deps import get_current_admin

router = APIRouter()


@router.get("", response_model=list[ProjectRead])
async def list_projects(
    featured: bool | None = Query(default=None),
    skill: str | None = Query(default=None),
    db: AsyncSession = Depends(get_db),
) -> Any:

    stmt = select(Project).options(selectinload(Project.skills))
    if featured is not None:
        stmt = stmt.where(Project.is_featured == featured)
    if skill:
        stmt = stmt.join(Project.skills).where(Skill.name.ilike(skill))
    return await db.execute(stmt.order_by(Project.created_at.desc())).scalars().unique().all()


@router.get("/{slug}", response_model=ProjectRead)
async def get_project_by_slug(
    slug: str, 
    db: AsyncSession = Depends(get_db)
) -> Any:
    project = await db.execute(
        select(Project)
        .options(selectinload(Project.skills))
        .where(Project.slug == slug)
    ).scalar_one_or_none()

    if not project:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, 
            detail="Projet introuvable."
        )
    return project


@router.post("", response_model=ProjectRead, status_code=status.HTTP_201_CREATED)
async def create_project(
    payload: ProjectCreate,
    current_admin: User = Depends(get_current_admin),
    db: AsyncSession= Depends(get_db),
) -> Any:

    profile_id = current_admin.profile.id

    if await db.execute(select(Project).where(Project.slug == payload.slug)).scalar_one_or_none():
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT, 
            detail="Ce slug existe déjà."
        )

    if payload.experience_id is not None:
        exp = await db.execute(
            select(Experience).where(
                Experience.id == payload.experience_id,
                Experience.profile_id == profile_id,
            )
        ).scalar_one_or_none()
        if not exp:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND, 
                detail="Expérience introuvable."
            )

    data = payload.model_dump(mode="json", exclude={"skill_ids"})
    project = Project(**data, profile_id=profile_id)

    if payload.skill_ids:
        project.skills = await db.execute(
            select(Skill).where(
                Skill.id.in_(payload.skill_ids),
                Skill.profile_id == profile_id,
            )
        ).scalars().all()

    db.add(project)
    await db.commit()
    await db.refresh(project)
    return project


@router.patch("/{project_id}", response_model=ProjectRead)
async def update_project(
    project_id: int,
    payload: ProjectUpdate,
    current_admin: User = Depends(get_current_admin),
    db: AsyncSession = Depends(get_db),
) -> Any:
    profile_id = current_admin.profile.id
    project = await db.execute(
        select(Project)
        .options(selectinload(Project.skills))
        .where(Project.id == project_id, Project.profile_id == profile_id)
    ).scalar_one_or_none()

    if not project:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, 
            detail="Projet introuvable."
        )

    data = payload.model_dump(mode="json", exclude_unset=True)
    skill_ids = data.pop("skill_ids", None)

    if "slug" in data and data["slug"] != project.slug:
        exists = await db.execute(
            select(Project).where(Project.slug == data["slug"])
        ).scalar_one_or_none()

        if exists:
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT, 
                detail="Ce slug existe déjà."
            )

    if "experience_id" in data and data["experience_id"] is not None:
        exp = await db.execute(
            select(Experience).where(
                Experience.id == data["experience_id"],
                Experience.profile_id == profile_id,
            )
        ).scalar_one_or_none()

        if not exp:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND, 
                detail="Expérience introuvable."
            )

    for field, value in data.items():
        setattr(project, field, value)

    if skill_ids is not None:
        project.skills = await db.execute(
            select(Skill).where(
                Skill.id.in_(skill_ids),
                Skill.profile_id == profile_id,
            )
        ).scalars().all()

    await db.commit()
    await db.refresh(project)
    return project


@router.delete("/{project_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_project(
    project_id: int,
    current_admin: User = Depends(get_current_admin),
    db: AsyncSession = Depends(get_db),
) -> None:
    project = await db.execute(
        select(Project).where(
            Project.id == project_id,
            Project.profile_id == current_admin.profile.id,
        )
    ).scalar_one_or_none()

    if not project:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, 
            detail="Projet introuvable."
        )

    await db.delete(project)
    await db.commit()