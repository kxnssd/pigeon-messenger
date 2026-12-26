from datetime import UTC, datetime, timedelta
from uuid import UUID

from app.db.models import RefreshToken, User
from app.db.session import settings
from app.schemas.auth_schema import TokenResponse
from app.services.user_service import get_user_by_email
from app.utils.auth_utils import (
    create_access_token,
    create_refresh_token,
    hash_token,
    verify_password,
)
from fastapi import Response
from pydantic import EmailStr
from sqlalchemy.ext.asyncio import AsyncSession


async def authenticate_user(email: EmailStr, password: str, session: AsyncSession) -> User | None:
    user = await get_user_by_email(email, session)
    if (user is None) or (not await verify_password(password, user.password_hash)):
        return None
    return user

async def store_refresh_token(user_id: UUID, token_hash: str, session: AsyncSession) -> RefreshToken:
    refresh_token = RefreshToken(
        user_id=user_id,
        token_hash=token_hash,
        expires_at=datetime.now(UTC) + timedelta(days=settings.JWT_REFRESH_EXPIRE_DAYS)
    )
    session.add(refresh_token)
    await session.commit()
    return refresh_token

async def issue_tokens(user_id: UUID, response: Response, session: AsyncSession) -> TokenResponse:
    access_token = await create_access_token(user_id)
    refresh_token = await create_refresh_token()
    refresh_token_hashed = await hash_token(refresh_token)
    await store_refresh_token(user_id, refresh_token_hashed, session)

    response.set_cookie(
        key="refresh_token",
        value=refresh_token,
        httponly=True,
        secure=True,
        samesite="lax",
        path="/auth"
    )
    
    return TokenResponse(access_token=access_token)