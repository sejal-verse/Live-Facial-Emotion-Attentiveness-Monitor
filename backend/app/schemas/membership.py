from datetime import datetime

from pydantic import BaseModel, ConfigDict


class ClassroomJoinRequest(BaseModel):
    class_code: str


class ClassroomMemberResponse(BaseModel):
    id: int
    classroom_id: int
    student_id: int
    joined_at: datetime

    model_config = ConfigDict(from_attributes=True)
    