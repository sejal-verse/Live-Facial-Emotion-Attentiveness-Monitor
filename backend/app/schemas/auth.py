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
    roll_number: str | None = Field(default=None, max_length=50)
    department: str | None = Field(default=None, max_length=100)
    semester: int | None = Field(default=None, ge=1, le=12)
    phone: str | None = Field(default=None, max_length=20)

    @field_validator("email")
    @classmethod
    def validate_email(cls, value):
        return normalize_email(value)

    @field_validator("full_name", mode="before")
    @classmethod
    def clean_full_name(cls, value):
        if isinstance(value, str):
            return value.strip()
        return value

    @field_validator("roll_number", mode="before")
    @classmethod
    def clean_roll_number(cls, value):
        if isinstance(value, str):
            value = value.strip()
            return value if value else None
        return value

    @field_validator("department", "phone", mode="before")
    @classmethod
    def clean_optional_fields(cls, value):
        if isinstance(value, str):
            value = value.strip()
            return value if value else None
        return value

    @field_validator("semester", mode="before")
    @classmethod
    def reject_boolean_semester(cls, value):
        if isinstance(value, bool):
            raise ValueError("Boolean values are not allowed for semester")
        return value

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
    