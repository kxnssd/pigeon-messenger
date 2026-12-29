from datetime import UTC, datetime
from typing import Annotated
from urllib.parse import urlencode

from app.config import settings
from app.db.models import RefreshToken
from app.db.session import get_db
from app.dependencies.auth_dep import get_current_user
from app.schemas.auth_schema import (
    CompleteSignupRequest,
    OnboardingInfoResponse,
    TokenResponse,
)
from app.schemas.user_schema import OAuthUserCreate, UserCreate, UserLogin
from app.services.auth_service import (
    authenticate_user,
    create_access_token,
    create_onboarding_token,
    issue_tokens,
    issue_user_google_data,
    store_refresh_token,
    verify_onboarding_token,
)
from app.services.user_service import (
    create_oauth_user,
    create_user,
    get_user_by_email,
    get_user_by_username,
)
from app.utils.auth_utils import create_refresh_token, hash_token
from fastapi import APIRouter, Cookie, Depends, HTTPException, Request, Response, status
from fastapi.responses import RedirectResponse
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.ext.asyncio import AsyncSession

auth_router = APIRouter()

@auth_router.post("/login", status_code=status.HTTP_200_OK, response_model=TokenResponse)
async def login(
    user_data: UserLogin,
    response: Response,
    session: Annotated[AsyncSession, Depends(get_db)]
) -> TokenResponse:
    user = await authenticate_user(user_data.email, user_data.password, session)
    if user is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect email or password"
        )

    return await issue_tokens(user_id=user.id, response=response, session=session)

@auth_router.post("/signup", status_code=status.HTTP_201_CREATED, response_model=TokenResponse)
async def signup(
    user_data: UserCreate,
    response: Response,
    session: Annotated[AsyncSession, Depends(get_db)]
) -> TokenResponse:
    try:
        user = await create_user(user_data, session)
    except IntegrityError:
        await session.rollback()
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="A user with that username or email already exists"
        )

    return await issue_tokens(user_id=user.id, response=response, session=session)

@auth_router.get("/google")
async def login_google() -> RedirectResponse:
    params = {
        "client_id": settings.GOOGLE_CLIENT_ID,
        "redirect_uri": settings.GOOGLE_REDIRECT_URI,
        "response_type": "code",
        "scope": "openid email profile",
        "prompt": "select_account"
    }
    return RedirectResponse(f"{settings.GOOGLE_AUTH_ENDPOINT}?{urlencode(params)}")

@auth_router.get("/google/callback")
async def auth_callback(
    request: Request,
    session: Annotated[AsyncSession, Depends(get_db)]
) -> RedirectResponse:
    code = request.query_params.get("code")
    if not code:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Authorization code not found"
        )

    userinfo = await issue_user_google_data(code=code)
    email = userinfo.get("email")
    if not isinstance(email, str):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Failed to retrieve user email from Google"
        )

    user = await get_user_by_email(
        user_email=email,
        session=session
    )

    if user:
        refresh_token = await create_refresh_token()
        token_hash = await hash_token(refresh_token)
        await store_refresh_token(
            user_id=user.id,
            token_hash=token_hash,
            session=session
        )
        redirect = RedirectResponse(url=settings.FRONTEND_URL)
        redirect.set_cookie(
            key="refresh_token",
            value=refresh_token,
            httponly=True,
            secure=True,
            samesite="lax",
            path="/auth",
            max_age=settings.JWT_REFRESH_EXPIRE_DAYS * 60 * 60 * 24
        )
        return redirect

    onboarding_token = await create_onboarding_token(userinfo=userinfo)
    redirect = RedirectResponse(url=f"{settings.FRONTEND_URL}/complete-profile")
    redirect.set_cookie(
        key="onboarding_token",
        value=onboarding_token,
        httponly=True,
        secure=True,
        samesite="lax",
        path="/auth",
        max_age=settings.ONBOARDING_TOKEN_EXPIRE_MINUTES * 60
    )
    return redirect

@auth_router.post("/complete-signup")
async def complete_signup(
    body: CompleteSignupRequest,
    response: Response,
    session: Annotated[AsyncSession, Depends(get_db)],
    onboarding_token: Annotated[str | None, Cookie()] = None
) -> TokenResponse:
    if not onboarding_token:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Missing onboarding token"
        )

    payload = await verify_onboarding_token(onboarding_token)
    if await get_user_by_email(user_email=payload.email, session=session):
        response.delete_cookie(key="onboarding_cookie", path="/auth")
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="An account with this email already exists"
        )

    if body.username and await get_user_by_username(username=body.username, session=session):
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Username is already taken"
        )
    user_data = OAuthUserCreate(
        username=body.username,
        display_name=payload.display_name,
        bio=body.bio,
        email=payload.email
    )
    user = await create_oauth_user(user_data=user_data, session=session)

    refresh_token = await create_refresh_token()
    token_hash = await hash_token(refresh_token)
    await store_refresh_token(user_id=user.id, token_hash=token_hash, session=session)

    response.delete_cookie(key="onboarding_token", path="/auth")
    response.set_cookie(
        key="refresh_token",
        value=refresh_token,
        httponly=True,
        secure=True,
        samesite="lax",
        path="/auth",
        max_age=settings.JWT_REFRESH_EXPIRE_DAYS * 60 * 60 * 24
    )

    access_token = await create_access_token(user.id)
    return TokenResponse(access_token=access_token)

@auth_router.get("/onboarding-info", status_code=status.HTTP_200_OK, response_model=OnboardingInfoResponse)
async def get_onboarding_info(
    onboarding_token: Annotated[str | None, Cookie()] = None
) -> OnboardingInfoResponse:
    if not onboarding_token:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Missing onboarding token"
        )

    payload = await verify_onboarding_token(token=onboarding_token)
    return OnboardingInfoResponse(
        email=payload.email,
        display_name=payload.display_name,
        picture=payload.picture
    )

@auth_router.post("/refresh", status_code=status.HTTP_200_OK, response_model=TokenResponse)
async def refresh(
    response: Response,
    session: Annotated[AsyncSession, Depends(get_db)],
    refresh_token: Annotated[str | None, Cookie()] = None
) -> TokenResponse:
    if refresh_token is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Missing refresh token"
        )

    old_hash = await hash_token(refresh_token)
    result = await session.execute(
        select(RefreshToken).where(RefreshToken.token_hash == old_hash)
    )
    db_token = result.scalar_one_or_none()

    if db_token is None or db_token.revoked or db_token.expires_at < datetime.now(UTC):
        response.delete_cookie(key="refresh_token", path="/auth")
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid or expired refresh token"
        )
    db_token.revoked = True
    new_token = await create_refresh_token()
    new_hash = await hash_token(new_token)

    await store_refresh_token(db_token.user_id, new_hash, session)

    response.set_cookie(
        key="refresh_token",
        value=new_token,
        httponly=True,
        secure=True,
        samesite="lax",
        path="/auth",
        max_age=settings.JWT_REFRESH_EXPIRE_DAYS * 60 * 60 * 24
    )

    new_access_token = await create_access_token(db_token.user_id)
    return TokenResponse(access_token=new_access_token)


@auth_router.get("/dashboard", dependencies=[Depends(get_current_user)])
async def protected_endpoint():
    return {"logged": "in"}