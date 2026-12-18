from datetime import datetime

from sqlalchemy import (
    Integer,
    String,
    DateTime,
    ForeignKey,
    CheckConstraint,
    func,
)
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.database import Base


class MonitoringRecord(Base):
    __tablename__ = "monitoring_records"

    __table_args__ = (
        CheckConstraint(
            "attention >= 0 AND attention <= 100",
            name="check_attention_range",
        ),
        CheckConstraint(
            "warning_count >= 0",
            name="check_warning_count",
        ),
        CheckConstraint(
            "distraction_status IN ('Focused', 'Distracted')",
            name="check_distraction_status",
        ),
    )

    id: Mapped[int] = mapped_column(
        Integer,
        primary_key=True,
        index=True,
    )

    classroom_id: Mapped[int] = mapped_column(
        ForeignKey("classrooms.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )

    student_id: Mapped[int] = mapped_column(
        ForeignKey("users.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )

    attention: Mapped[int] = mapped_column(
        Integer,
        nullable=False,
    )

    distraction_status: Mapped[str] = mapped_column(
        String(20),
        nullable=False,
    )

    warning_count: Mapped[int] = mapped_column(
        Integer,
        default=0,
        nullable=False,
    )

    recorded_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        nullable=False,
    )

    classroom = relationship("Classroom")
    student = relationship("User")
    