from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.dependencies import require_role
from app.models import User, Classroom, ClassroomMember, MonitoringRecord
from app.schemas.monitoring import MonitoringCreate, MonitoringResponse


router = APIRouter(
    prefix="/monitoring",
    tags=["Monitoring"],
)


@router.post(
    "/{classroom_id}",
    response_model=MonitoringResponse,
    status_code=status.HTTP_201_CREATED,
)
def save_monitoring_record(
    classroom_id: int,
    monitoring_data: MonitoringCreate,
    current_user: User = Depends(require_role("student")),
    db: Session = Depends(get_db),
):
    # Verify classroom exists.
    classroom = db.get(Classroom, classroom_id)

    if not classroom or not classroom.is_active:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Active classroom not found",
        )

    # Verify student membership.
    membership = db.scalar(
        select(ClassroomMember).where(
            ClassroomMember.classroom_id == classroom_id,
            ClassroomMember.student_id == current_user.id,
        )
    )

    if not membership:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="You have not joined this classroom",
        )

    # Save monitoring estimate.
    record = MonitoringRecord(
        classroom_id=classroom_id,
        student_id=current_user.id,
        attention=monitoring_data.attention,
        distraction_status=monitoring_data.distraction_status,
        warning_count=monitoring_data.warning_count,
    )

    db.add(record)
    db.commit()
    db.refresh(record)

    return record


@router.get(
    "/classroom/{classroom_id}",
    response_model=list[MonitoringResponse],
)
def get_classroom_monitoring(
    classroom_id: int,
    current_user: User = Depends(require_role("teacher")),
    db: Session = Depends(get_db),
):
    classroom = db.get(Classroom, classroom_id)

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

    records = db.scalars(
        select(MonitoringRecord)
        .where(MonitoringRecord.classroom_id == classroom_id)
        .order_by(MonitoringRecord.recorded_at.desc())
    ).all()

    return records
