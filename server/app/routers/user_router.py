from typing import Annotated
from uuid import UUID

from app.db.session import get_db
from app.services import user_service
from fastapi import APIRouter, Depends, HTTPException, status
from pydantic import EmailStr
from sqlalchemy.exc import IntegrityError
from sqlalchemy.ext.asyncio import AsyncSession

from app.schemas.user_schema import UserCreate, UserRead

user_router = APIRouter()

@user_router.get("/user", status_code=status.HTTP_200_OK)
async def test_query_user(
    session: Annotated[AsyncSession, Depends(get_db)],
    user_email: EmailStr | None = None,
    user_id: UUID | None = None
) -> UserRead | None:
    user = None
    if user_id != None:
        user = await user_service.get_user_by_id(user_id, session)
    elif user_email != None:
        user = await user_service.get_user_by_email(user_email, session)
    return UserRead.model_validate(user)
