import re
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field, field_validator


# Registration request
class RegisterRequest(BaseModel):
    email: str
    password: str = Field(min_length=8, max_length=128)
    role: Literal["student", "teacher"]

    @field_validator("email")
    @classmethod
    def validate_email(cls, value):
        value = value.strip().lower()

        if not re.fullmatch(r"[^@\s]+@[^@\s]+\.[^@\s]+", value):
            raise ValueError("Invalid email address")

        return value


# Login request
class LoginRequest(BaseModel):
    email: str
    password: str


# JWT response
class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"


# User information response
class UserResponse(BaseModel):
    id: int
    email: str
    role: str

    model_config = ConfigDict(from_attributes=True)
    