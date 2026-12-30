from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import select
from sqlalchemy.orm import Session
from sqlalchemy.exc import IntegrityError

from app.core.database import get_db
from app.core.dependencies import require_role
from app.models import User, Classroom, ClassroomMember, StudentProfile
from app.schemas.membership import (
    ClassroomJoinRequest,
    ClassroomMemberResponse,
)


router = APIRouter(
    prefix="/memberships",
    tags=["Classroom Membership"],
)


@router.post(
    "/join",
    response_model=ClassroomMemberResponse,
    status_code=status.HTTP_201_CREATED,
)
def join_classroom(
    join_data: ClassroomJoinRequest,
    current_user: User = Depends(require_role("student")),
    db: Session = Depends(get_db),
):
    # Verify that the student has a registered profile.
    student_profile = db.scalar(
        select(StudentProfile).where(
            StudentProfile.user_id == current_user.id
        )
    )

    if not student_profile:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Student profile not found",
        )

    # Find the classroom using its class code.
    classroom = db.scalar(
        select(Classroom).where(
            Classroom.class_code == join_data.class_code.strip().upper()
        )
    )

    if not classroom or not classroom.is_active:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Active classroom not found",
        )

    # Check whether the student has already joined.
    existing_membership = db.scalar(
        select(ClassroomMember).where(
            ClassroomMember.classroom_id == classroom.id,
            ClassroomMember.student_id == current_user.id,
        )
    )

    if existing_membership:
        return existing_membership

    # Create the membership.
    membership = ClassroomMember(
        classroom_id=classroom.id,
        student_id=current_user.id,
    )

    db.add(membership)

    try:
        db.commit()
        db.refresh(membership)
        return membership

    except IntegrityError:
        db.rollback()

        existing_membership = db.scalar(
            select(ClassroomMember).where(
                ClassroomMember.classroom_id == classroom.id,
                ClassroomMember.student_id == current_user.id,
            )
        )

        if existing_membership:
            return existing_membership

        raise
    