from typing import Annotated

from app.db.session import get_db
from app.schemas.auth_schema import TokenResponse
from app.schemas.user_schema import UserCreate, UserLogin, UserMe
from app.services import auth_service, user_service
from app.utils.auth_utils import create_access_token
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.exc import IntegrityError
from sqlalchemy.ext.asyncio import AsyncSession

auth_router = APIRouter()

@auth_router.post("/login", status_code=status.HTTP_200_OK, response_model=TokenResponse)
async def login(
    user_data: UserLogin,
    session: Annotated[AsyncSession, Depends(get_db)]
):
    user = await auth_service.authenticate_user(user_data.email, user_data.password, session)
    if user is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect email or password"
        )
    access_token = await create_access_token(user.id)
    return TokenResponse(access_token=access_token)

@auth_router.post("/signup", status_code=status.HTTP_201_CREATED, response_model=UserMe)
async def signup(
    user_data: UserCreate,
    session: Annotated[AsyncSession, Depends(get_db)]
) -> UserMe:
    try:
        user = await user_service.create_user(user_data, session)
    except IntegrityError:
        await session.rollback()
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="A user with that username or email already exists"
        )
    return UserMe.model_validate(user)
