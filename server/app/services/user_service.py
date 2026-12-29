from uuid import UUID

from app.db.models import User
from app.schemas.user_schema import OAuthUserCreate, UserCreate
from app.utils.auth_utils import hash_password
from pydantic import EmailStr
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession


async def get_user_by_id(user_id: UUID, session: AsyncSession) -> User | None:
    return await session.get(User, user_id)

async def get_user_by_email(user_email: EmailStr, session: AsyncSession) -> User | None:
    stmt = select(User).where(User.email == user_email)
    result = await session.execute(stmt)
    return result.scalar_one_or_none()

async def get_user_by_username(username, session: AsyncSession) -> User | None:
    stmt = select(User).where(User.username == username)
    result = await session.execute(stmt)
    return result.scalar_one_or_none()

async def create_user(user_data: UserCreate, session: AsyncSession) -> User:
    hashed_password = await hash_password(user_data.password)
    user = User(
        username=user_data.username,
        display_name=user_data.display_name,
        bio=user_data.bio,
        email=user_data.email,
        password_hash=hashed_password
    )
    session.add(user)
    await session.commit()
    await session.refresh(user)

    return user

async def create_oauth_user(user_data: OAuthUserCreate, session: AsyncSession):
    user = User(
        username=user_data.username,
        display_name=user_data.display_name,
        bio=user_data.bio,
        email=user_data.email
    )
    session.add(user)
    await session.commit()
    await session.refresh(user)

    return user
