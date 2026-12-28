from datetime import datetime
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field, field_validator


class MonitoringCreate(BaseModel):
    attention: int = Field(ge=0, le=100)
    distraction_status: Literal["Focused", "Distracted"]
    warning_count: int = Field(ge=0)

    @field_validator("attention", "warning_count", mode="before")
    @classmethod
    def reject_boolean_values(cls, value):
        if isinstance(value, bool):
            raise ValueError("Boolean values are not allowed")
        return value


class MonitoringResponse(BaseModel):
    id: int
    classroom_id: int
    student_id: int
    attention: int
    distraction_status: str
    warning_count: int
    recorded_at: datetime

    model_config = ConfigDict(from_attributes=True)
    