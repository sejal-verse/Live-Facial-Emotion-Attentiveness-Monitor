from datetime import datetime

from sqlalchemy import String, Integer, DateTime, CheckConstraint, func
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.database import Base


class User(Base):
    __tablename__ = "users"

    __table_args__ = (
        CheckConstraint(
            "role IN ('student', 'teacher')",
            name="check_user_role",
        ),
    )

    id: Mapped[int] = mapped_column(
        Integer,
        primary_key=True,
        index=True,
    )

    email: Mapped[str] = mapped_column(
        String(255),
        unique=True,
        index=True,
        nullable=False,
    )

    password_hash: Mapped[str] = mapped_column(
        String(255),
        nullable=False,
    )

    role: Mapped[str] = mapped_column(
        String(20),
        nullable=False,
    )

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        nullable=False,
    )

    student_profile = relationship(
        "StudentProfile",
        back_populates="user",
        uselist=False,
    )

    teacher_profile = relationship(
        "TeacherProfile",
        back_populates="user",
        uselist=False,
    )

    classrooms = relationship(
        "Classroom",
        back_populates="teacher",
        foreign_keys="Classroom.teacher_id",
    )

    memberships = relationship(
        "ClassroomMember",
        back_populates="student",
        foreign_keys="ClassroomMember.student_id",
        cascade="all, delete-orphan",
        passive_deletes=True,
    )
    