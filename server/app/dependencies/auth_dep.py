from typing import Annotated
from uuid import UUID

import jwt
from app.config import settings
from app.db.models import User
from app.db.session import get_db
from app.services.user_service import get_user_by_id
from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from sqlalchemy.ext.asyncio import AsyncSession

security = HTTPBearer()

async def get_current_user(
    credentials: Annotated[HTTPAuthorizationCredentials, Depends(security)],
    session: Annotated[AsyncSession, Depends(get_db)]
) -> User:
    token = credentials.credentials
    credentials_exception = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Invalid credentials",
        headers={"WWW-Authenticate": "Bearer"}
    )

    try:
        payload = jwt.decode(
            jwt=token,
            key=settings.JWT_PUBLIC_KEY,
            algorithms=[settings.JWT_ALGORITHM]
        )
        sub = payload.get("sub")
        if sub is None: raise credentials_exception
        user_id = UUID(sub)
    except (jwt.PyJWTError, ValueError):
        raise credentials_exception

    user = await get_user_by_id(user_id, session)
    if user is None: raise credentials_exception

    return user