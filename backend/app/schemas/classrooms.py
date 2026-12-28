from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field, field_validator


class ClassroomCreate(BaseModel):
    class_name: str = Field(min_length=2, max_length=150)
    subject: str = Field(min_length=2, max_length=150)

    @field_validator("class_name", "subject", mode="before")
    @classmethod
    def strip_whitespace(cls, value):
        if isinstance(value, str):
            return value.strip()
        return value


class ClassroomResponse(BaseModel):
    id: int
    class_code: str
    class_name: str
    subject: str
    teacher_id: int
    created_at: datetime
    is_active: bool

    model_config = ConfigDict(from_attributes=True)
    