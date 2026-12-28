import secrets

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.dependencies import require_role
from app.models import User, Classroom
from app.schemas.classrooms import ClassroomCreate, ClassroomResponse


router = APIRouter(
    prefix="/classrooms",
    tags=["Classrooms"],
)


@router.post(
    "/",
    response_model=ClassroomResponse,
    status_code=status.HTTP_201_CREATED,
)
def create_classroom(
    classroom_data: ClassroomCreate,
    current_user: User = Depends(require_role("teacher")),
    db: Session = Depends(get_db),
):
    for _ in range(5):
        class_code = "CLASS-" + secrets.token_hex(3).upper()

        classroom = Classroom(
            class_code=class_code,
            class_name=classroom_data.class_name,
            subject=classroom_data.subject,
            teacher_id=current_user.id,
        )

        db.add(classroom)

        try:
            db.commit()
            db.refresh(classroom)
            return classroom

        except IntegrityError:
            db.rollback()

            existing_code = db.scalar(
                select(Classroom.id).where(
                    Classroom.class_code == class_code
                )
            )

            if existing_code is None:
                raise

    raise HTTPException(
        status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
        detail="Could not generate a unique classroom code. Please try again.",
    )


@router.get(
    "/",
    response_model=list[ClassroomResponse],
)
def get_teacher_classrooms(
    current_user: User = Depends(require_role("teacher")),
    db: Session = Depends(get_db),
):
    classrooms = db.scalars(
        select(Classroom)
        .where(Classroom.teacher_id == current_user.id)
        .order_by(Classroom.created_at.desc())
    ).all()

    return classrooms


@router.get(
    "/{class_code}",
    response_model=ClassroomResponse,
)
def get_classroom(
    class_code: str,
    current_user: User = Depends(require_role("teacher")),
    db: Session = Depends(get_db),
):
    classroom = db.scalar(
        select(Classroom).where(
            Classroom.class_code == class_code.upper()
        )
    )

    if not classroom:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Classroom not found",
        )

    if classroom.teacher_id != current_user.id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="You do not own this classroom",
        )

    return classroom
