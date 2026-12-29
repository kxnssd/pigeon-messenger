from datetime import datetime
from uuid import UUID

from app.constants import (
    BIO_MAX_LENGTH,
    DISPLAY_NAME_MAX_LENGTH,
    DISPLAY_NAME_MIN_LENGTH,
    EMAIL_MAX_LENGTH,
    USERNAME_MAX_LENGTH,
    USERNAME_MIN_LENGTH,
)
from pydantic import BaseModel, EmailStr, Field


class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "Bearer"

class TokenPayload(BaseModel):
    sub: UUID
    iat: int
    exp: int | datetime
    refresh: bool

class OnboardingTokenPayload(BaseModel):
    email: EmailStr
    display_name: str
    picture: str = ""
    google_sub: str = ""
    iat: int
    exp: int | datetime

class OnboardingInfoResponse(BaseModel):
    email: EmailStr = Field(
        max_length=EMAIL_MAX_LENGTH
    )

    display_name: str = Field(
        min_length=DISPLAY_NAME_MIN_LENGTH,
        max_length=DISPLAY_NAME_MAX_LENGTH
    )
    picture: str

class CompleteSignupRequest(BaseModel):
    username: str = Field(
        min_length=USERNAME_MIN_LENGTH,
        max_length=USERNAME_MAX_LENGTH,
        pattern=r"^[a-zA-Z0-9_]+$"
    )

    display_name: str = Field(
        min_length=DISPLAY_NAME_MIN_LENGTH,
        max_length=DISPLAY_NAME_MAX_LENGTH
    )

    bio: str | None = Field(
        default=None,
        max_length=BIO_MAX_LENGTH
    )