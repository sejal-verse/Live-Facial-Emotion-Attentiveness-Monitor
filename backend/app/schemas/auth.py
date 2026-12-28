import re
from typing import Literal

from pydantic import (
    BaseModel,
    ConfigDict,
    Field,
    field_validator,
    model_validator,
)


def normalize_email(value: str) -> str:
    value = value.strip().lower()

    if not re.fullmatch(r"[^@\s]+@[^@\s]+\.[^@\s]+", value):
        raise ValueError("Invalid email address")

    return value


class RegisterRequest(BaseModel):
    email: str
    password: str = Field(min_length=8, max_length=128)
    role: Literal["student", "teacher"]

    full_name: str = Field(min_length=2, max_length=150)
    roll_number: str | None = None
    department: str | None = None
    semester: int | None = Field(default=None, ge=1, le=12)
    phone: str | None = None

    @field_validator("email")
    @classmethod
    def validate_email(cls, value):
        return normalize_email(value)

    @field_validator("roll_number", mode="before")
    @classmethod
    def clean_roll_number(cls, value):
        if value is None:
            return None

        value = value.strip()
        return value if value else None

    @model_validator(mode="after")
    def validate_profile(self):
        if self.role == "student" and not self.roll_number:
            raise ValueError("Student roll number is required")

        return self


class LoginRequest(BaseModel):
    email: str
    password: str

    @field_validator("email")
    @classmethod
    def validate_email(cls, value):
        return normalize_email(value)


class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"


class UserResponse(BaseModel):
    id: int
    email: str
    role: str

    model_config = ConfigDict(from_attributes=True)
