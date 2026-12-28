from datetime import datetime

from pydantic import BaseModel, ConfigDict, field_validator


class ClassroomJoinRequest(BaseModel):
    class_code: str

    @field_validator("class_code", mode="before")
    @classmethod
    def normalize_class_code(cls, value):
        if isinstance(value, str):
            return value.strip().upper()
        return value


class ClassroomMemberResponse(BaseModel):
    id: int
    classroom_id: int
    student_id: int
    joined_at: datetime

    model_config = ConfigDict(from_attributes=True)
    