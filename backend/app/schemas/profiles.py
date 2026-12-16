from pydantic import BaseModel, ConfigDict


class StudentProfileResponse(BaseModel):
    id: int
    user_id: int
    full_name: str
    roll_number: str
    department: str | None
    semester: int | None
    phone: str | None

    model_config = ConfigDict(from_attributes=True)


class TeacherProfileResponse(BaseModel):
    id: int
    user_id: int
    full_name: str
    department: str | None
    phone: str | None

    model_config = ConfigDict(from_attributes=True)
    