from datetime import datetime
from uuid import UUID

from app.constants import (
    BIO_MAX_LENGTH,
    DISPLAY_NAME_MAX_LENGTH,
    DISPLAY_NAME_MIN_LENGTH,
    EMAIL_MAX_LENGTH,
    PASSWORD_MAX_LENGTH,
    PASSWORD_MIN_LENGTH,
    USERNAME_MAX_LENGTH,
    USERNAME_MIN_LENGTH,
)
from pydantic import (
    BaseModel,
    ConfigDict,
    EmailStr,
    Field,
)


class UserCreate(BaseModel):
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

    email: EmailStr = Field(
        max_length=EMAIL_MAX_LENGTH
    )

    password: str = Field(
        min_length=PASSWORD_MIN_LENGTH,
        max_length=PASSWORD_MAX_LENGTH
    )

class OAuthUserCreate(BaseModel):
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

    email: EmailStr = Field(
        max_length=EMAIL_MAX_LENGTH
    )

class UserRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    username: str
    display_name: str
    bio: str | None
    created_at: datetime

class UserUpdate(BaseModel):
    username: str | None = Field(
        default=None,
        min_length=USERNAME_MIN_LENGTH,
        max_length=USERNAME_MAX_LENGTH,
        pattern=r"^[a-zA-Z0-9_]+$"
    )

    display_name: str | None = Field(
        default=None,
        min_length=DISPLAY_NAME_MIN_LENGTH,
        max_length=DISPLAY_NAME_MAX_LENGTH
    )

    bio: str | None = Field(
        default=None,
        max_length=BIO_MAX_LENGTH
    )

class UserLogin(BaseModel):
    email: EmailStr = Field(
        max_length=EMAIL_MAX_LENGTH
    )

    password: str = Field(
        min_length=PASSWORD_MIN_LENGTH,
        max_length=PASSWORD_MAX_LENGTH
    )

class UserMe(UserRead):
    email: str