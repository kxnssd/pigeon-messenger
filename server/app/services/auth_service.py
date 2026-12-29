from datetime import UTC, datetime, timedelta
from uuid import UUID

import jwt
from app.db.models import RefreshToken, User
from app.db.session import settings
from app.schemas.auth_schema import OnboardingTokenPayload, TokenPayload, TokenResponse
from app.services.user_service import get_user_by_email
from app.utils.auth_utils import (
    create_refresh_token,
    hash_token,
    verify_password,
)
from fastapi import HTTPException, Response, status
from httpx import AsyncClient
from pydantic import EmailStr, ValidationError
from sqlalchemy.ext.asyncio import AsyncSession


async def authenticate_user(email: EmailStr, password: str, session: AsyncSession) -> User | None:
    user = await get_user_by_email(email, session)
    if user is None or user.password_hash is None or not await verify_password(password, user.password_hash):
        return None
    return user

async def create_access_token(user_id: UUID, refresh: bool = False) -> str:
    now = datetime.now(UTC)
    exp = timedelta(days=settings.JWT_REFRESH_EXPIRE_DAYS) if refresh else timedelta(minutes=settings.JWT_EXPIRE_MINUTES)

    payload = TokenPayload(
        sub=user_id,
        iat=int(now.timestamp()),
        exp=int((now + exp).timestamp()),
        refresh=refresh,
    )

    return jwt.encode(
        payload=payload.model_dump(mode="json"),
        key=settings.JWT_PRIVATE_KEY,
        algorithm=settings.JWT_ALGORITHM
    )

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

async def issue_user_google_data(code: str) -> dict:
    data = {
        "code": code,
        "client_id": settings.GOOGLE_CLIENT_ID,
        "client_secret": settings.GOOGLE_CLIENT_SECRET,
        "redirect_uri": settings.GOOGLE_REDIRECT_URI,
        "grant_type": "authorization_code"
    }

    async with AsyncClient() as client:
        token_res = await client.post(settings.GOOGLE_TOKEN_ENDPOINT, data=data)
        if token_res.status_code != 200:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Failed to retrieve authorization code"
            )
        token_data = token_res.json()
        access_token = token_data.get("access_token")

        if not access_token:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Failed to retrieve access token"
            )

        headers = {"Authorization": f"Bearer {access_token}"}
        userinfo_response = await client.get(settings.GOOGLE_USERINFO_ENDPOINT, headers=headers)
        if userinfo_response.status_code != 200:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Failed to retrieve user info from Google"
            )
        userinfo = userinfo_response.json()

    return userinfo

async def create_onboarding_token(userinfo: dict) -> str:
    now = datetime.now(UTC)
    onboarding_exp = now + timedelta(minutes=settings.ONBOARDING_TOKEN_EXPIRE_MINUTES)

    payload = OnboardingTokenPayload(
        email=userinfo["email"],
        display_name=userinfo.get("name", ""),
        picture=userinfo.get("picture", ""),
        google_sub=userinfo.get("id", ""),
        iat=int(now.timestamp()),
        exp=int(onboarding_exp.timestamp()),
    )

    return jwt.encode(
        payload=payload.model_dump(),
        key=settings.ONBOARDING_SECRET_KEY,
        algorithm=settings.ONBOARDING_ALGORITHM
    )

async def verify_onboarding_token(token: str) -> OnboardingTokenPayload:
    try:
        raw_payload = jwt.decode(
            jwt=token,
            key=settings.ONBOARDING_SECRET_KEY,
            algorithms=[settings.ONBOARDING_ALGORITHM]
        )
        return OnboardingTokenPayload.model_validate(raw_payload)
    except (jwt.PyJWTError, ValidationError):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid or expired onboarding token"
        )