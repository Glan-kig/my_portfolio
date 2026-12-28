from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPAuthorizationCredentials

from sqlalchemy import select
from sqlalchemy.orm import selectinload
from sqlalchemy.ext.asyncio import AsyncSession
from app.db.session import get_db

from app.core.security import decode_access_token, bearer_scheme

from app.models.user import User



async def get_current_admin(
    credentiials: HTTPAuthorizationCredentials = Depends(bearer_scheme),
    db: AsyncSession = Depends(get_db),
) -> User:
    credentiials_exception = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Token invalide ou expiré.",
        headers={"WWW-Authenticate": "Bearer"},
    )

    try:
        user_id = decode_access_token(credentiials)
    
        user = await db.execute(
            select(User)
            .options(selectinload(User.profile))
            .where(User.id == user_id)
        ).scalar_one_or_none()
    
        if user is None or not user.is_active:
            raise credentiials_exception

        return user
    
    except:
        return credentiials_exception
    
    