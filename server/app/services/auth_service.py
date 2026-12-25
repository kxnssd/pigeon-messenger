from app.db.models import User
from app.services.user_service import get_user_by_email
from app.utils.auth_utils import verify_password
from pydantic import EmailStr
from sqlalchemy.ext.asyncio import AsyncSession


async def authenticate_user(email: EmailStr, password: str, session: AsyncSession) -> User | None:
    user = await get_user_by_email(email, session)
    if (user is None) or (not await verify_password(password, user.password_hash)):
        return None
    return user

