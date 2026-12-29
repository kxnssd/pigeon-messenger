import hashlib
import secrets

from pwdlib import PasswordHash

password_hash = PasswordHash.recommended()

async def hash_password(password: str) -> str:
    return password_hash.hash(password)

async def verify_password(plain_password: str | bytes, hashed_password: str | bytes) -> bool:
    return password_hash.verify(plain_password, hashed_password)

async def create_refresh_token() -> str:
    return secrets.token_urlsafe(32)

async def hash_token(token: str) -> str:
    return hashlib.sha256(token.encode("utf-8")).hexdigest()
