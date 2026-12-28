import jwt
from datetime import datetime, timedelta, timezone

from passlib.context import CryptContext

from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer


from app.core.config import settings


pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

bearer_scheme = HTTPBearer()


def verify_password(plain_password: str, hashed_password: str) -> bool:
    
    return pwd_context.verify(plain_password, hashed_password)


def get_password_hash(password: str) -> str:
    
    return pwd_context.hash(password)


# 2. GESTION DES TOKENS JWT (AUTHENTIFICATION)

def create_access_token(
    user_id: int
) -> str:
    expire = datetime.now(timezone.utc) + timedelta(minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES)
    payload = {
        "sub": str(user_id),
        "exp": expire,
    }

    return jwt.encode(
        payload,
        settings.SECRET_KEY,
        algorithm=settings.ALGORITHM
    )


def decode_access_token(
    credentiials: HTTPAuthorizationCredentials = Depends(bearer_scheme),   
) -> int:
    credentiials_exception = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Token invalide ou expiré.",
        headers={"WWW-Authenticate": "Bearer"},
    )
    
    try:
        payload = jwt.decode(
            credentiials.credentials,
            settings.SECRET_KEY,
            algorithms=[settings.ALGORITHM],
        )
        user_id_str = payload.get("sub")
        if user_id_str is None:
            raise credentiials_exception
        user_id = int(user_id_str)

        return user_id
    
    except (jwt.InvalidTokenError, ValueError):
        raise credentiials_exception 