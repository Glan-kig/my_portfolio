from typing import Any
from fastapi import Depends, HTTPException, status, APIRouter
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.session import get_db
from app.core.security import verify_password, create_access_token
from app.api.deps import get_current_admin
from app.models.user import User
from app.schemas.user import LoginRequest, Token, UserRead

router = APIRouter()

@router.post("/login", response_model=Token, summary="Authentification OAuth2")
async def login(
    payload: LoginRequest,
    db: AsyncSession = Depends(get_db)
) -> Any:

    result = await db.execute(
        select(User).where(User.email == payload.email)
    )
    user = result.scalar_one_or_none()

    if user is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Email incorrect.",
        )

    if not verify_password(payload.password, user.hashed_password):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Mot de passe incorrect.",
        )

    if not user.is_active:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Compte désactivé.",
        )

    access_token = create_access_token(user_id=user.id)
    return Token(access_token=access_token)


@router.get("/me", response_model=UserRead, summary="Récupère les informations de l'utilisateur connecté.")
def read_current_admin(
    current_admin: User = Depends(get_current_admin)
) -> Any:
    return current_admin