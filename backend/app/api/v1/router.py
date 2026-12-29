from fastapi import APIRouter

from app.api.v1.endpoints import (
    auth, profile, project, skill,
    language, experience, education,
    hobby, certification, contact
)

api_router = APIRouter()


api_router.include_router(
    auth.router,
    prefix="/auth",
    tags=["Auth"]
)


api_router.include_router(
    profile.router,
    tags=["Portfolio"]
)


api_router.include_router(
    project.router,
    prefix="/projects",
    tags=["Projects"]
)


api_router.include_router(
    skill.router,
    prefix="/skills",
    tags=["Skills"]
)


api_router.include_router(
    experience.router,
    prefix="/experiences",
    tags=["Experiences"]
)


api_router.include_router(
    language.router,
    prefix="/languages",
    tags=["Languages"]
)


api_router.include_router(
    hobby.router,
    prefix="/hobbies",
    tags=["Hobbies"]
)


api_router.include_router(
    education.router,
    prefix="/educations",
    tags=["Educations"]
)

api_router.include_router(
    certification.router,
    prefix="/certifications",
    tags=["Certifications"]
)

api_router.include_router(
    contact.router,
    prefix="/contacts",
    tags=["Contacts"]
)