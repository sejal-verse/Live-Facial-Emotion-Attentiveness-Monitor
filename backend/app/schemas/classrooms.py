from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field


class ClassroomCreate(BaseModel):
    class_name: str = Field(min_length=2, max_length=150)
    subject: str = Field(min_length=2, max_length=150)


class ClassroomResponse(BaseModel):
    id: int
    class_code: str
    class_name: str
    subject: str
    teacher_id: int
    created_at: datetime
    is_active: bool

    model_config = ConfigDict(from_attributes=True)
    