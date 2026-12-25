from datetime import UTC, datetime, timedelta
from uuid import UUID

import jwt
from app.config import settings
from app.schemas.auth_schema import TokenPayload, TokenResponse
from pwdlib import PasswordHash

password_hash = PasswordHash.recommended()

async def hash_password(password: str) -> str:
    return password_hash.hash(password)

async def verify_password(plain_password: str | bytes, hashed_password: str | bytes) -> bool:
    return password_hash.verify(plain_password, hashed_password)

async def create_access_token(user_id: UUID) -> str:
    now = datetime.now(UTC)
    payload = TokenPayload(
        sub=user_id,
        iat=now,
        exp=now + timedelta(minutes=settings.JWT_EXPIRE_MINUTES)
    )
    return jwt.encode(
        payload=payload.model_dump(mode="json"),
        key=settings.JWT_PRIVATE_KEY,
        algorithm=settings.JWT_ALGORITHM
    )

async def decode_access_token(token: str) -> TokenPayload:
    raw_payload = jwt.decode(
        jwt=token,
        key=settings.JWT_PUBLIC_KEY,
        algorithms=[settings.JWT_ALGORITHM]
    )
    return TokenPayload.model_validate(raw_payload)
