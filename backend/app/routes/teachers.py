from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.dependencies import require_role
from app.models import User, TeacherProfile
from app.schemas.profiles import TeacherProfileResponse


router = APIRouter(
    prefix="/teachers",
    tags=["Teachers"],
)


@router.get(
    "/me",
    response_model=TeacherProfileResponse,
)
def get_teacher_profile(
    current_user: User = Depends(require_role("teacher")),
    db: Session = Depends(get_db),
):
    profile = db.scalar(
        select(TeacherProfile).where(
            TeacherProfile.user_id == current_user.id
        )
    )

    if not profile:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Teacher profile not found",
        )

    return profile
