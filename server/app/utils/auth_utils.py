import hashlib
import secrets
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

async def create_access_token(user_id: UUID, refresh: bool = False) -> str:
    now = datetime.now(UTC)
    jwt_exp = now + timedelta(minutes=settings.JWT_EXPIRE_MINUTES)
    jwt_refresh_exp = now + timedelta(days=settings.JWT_REFRESH_EXPIRE_DAYS)

    payload = {
        "sub": str(user_id),
        "iat": int(now.timestamp()),
        "exp": int((jwt_exp if not refresh else jwt_refresh_exp).timestamp()),
        "refresh": refresh
    }

    return jwt.encode(
        payload=payload,
        key=settings.JWT_PRIVATE_KEY,
        algorithm=settings.JWT_ALGORITHM
    )

async def create_refresh_token() -> str:
    return secrets.token_urlsafe(32)

async def hash_token(token: str) -> str:
    return hashlib.sha256(token.encode("utf-8")).hexdigest()

async def decode_access_token(token: str) -> TokenPayload:
    raw_payload = jwt.decode(
        jwt=token,
        key=settings.JWT_PUBLIC_KEY,
        algorithms=[settings.JWT_ALGORITHM]
    )
    return TokenPayload.model_validate(raw_payload)
