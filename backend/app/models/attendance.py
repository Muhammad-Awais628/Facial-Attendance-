from datetime import date, datetime, time
from decimal import Decimal

from sqlalchemy import (
    BigInteger,
    Boolean,
    CheckConstraint,
    Date,
    DateTime,
    ForeignKey,
    ForeignKeyConstraint,
    Identity,
    Numeric,
    SmallInteger,
    String,
    Text,
    Time,
    UniqueConstraint,
    func,
)
from sqlalchemy.orm import Mapped, mapped_column

from app.models.base import Base


class AttendanceDevice(Base):
    __tablename__ = "attendance_devices"

    id: Mapped[int] = mapped_column(
        BigInteger, Identity(always=True), primary_key=True
    )
    device_name: Mapped[str] = mapped_column(String(100), nullable=False)
    device_identifier: Mapped[str] = mapped_column(
        String(100), unique=True, nullable=False
    )
    location: Mapped[str | None] = mapped_column(String(150))
    registered_by: Mapped[int | None] = mapped_column(
        BigInteger, ForeignKey("users.id")
    )
    is_active: Mapped[bool] = mapped_column(
        Boolean, nullable=False, server_default="true"
    )
    created_at: Mapped[datetime | None] = mapped_column(
        DateTime, server_default=func.now()
    )


class ClassTimetable(Base):
    __tablename__ = "class_timetable"

    id: Mapped[int] = mapped_column(
        BigInteger, Identity(always=True), primary_key=True
    )
    course_offering_id: Mapped[int] = mapped_column(
        BigInteger, ForeignKey("course_offerings.id"), nullable=False
    )
    day_of_week: Mapped[int] = mapped_column(SmallInteger, nullable=False)
    start_time: Mapped[time] = mapped_column(Time, nullable=False)
    end_time: Mapped[time] = mapped_column(Time, nullable=False)
    grace_period_minutes: Mapped[int] = mapped_column(
        SmallInteger, nullable=False, server_default="15"
    )
    room_number: Mapped[str | None] = mapped_column(String(50))
    effective_from: Mapped[date] = mapped_column(
        Date, nullable=False, server_default=func.current_date()
    )
    effective_until: Mapped[date | None] = mapped_column(Date)
    is_active: Mapped[bool] = mapped_column(
        Boolean, nullable=False, server_default="true"
    )
    created_at: Mapped[datetime | None] = mapped_column(
        DateTime, server_default=func.now()
    )

    __table_args__ = (
        CheckConstraint(
            "day_of_week BETWEEN 1 AND 7",
            name="class_timetable_day_check"
        ),
        CheckConstraint(
            "grace_period_minutes >= 0",
            name="class_timetable_grace_check"
        ),
        CheckConstraint(
            "end_time > start_time",
            name="class_timetable_time_check"
        ),
        CheckConstraint(
            "effective_until IS NULL OR "
            "effective_until >= effective_from",
            name="class_timetable_effective_date_check"
        ),
    )


class ClassScheduleException(Base):
    __tablename__ = "class_schedule_exceptions"

    id: Mapped[int] = mapped_column(
        BigInteger, Identity(always=True), primary_key=True
    )
    timetable_id: Mapped[int] = mapped_column(
        BigInteger, ForeignKey("class_timetable.id"), nullable=False
    )
    exception_date: Mapped[date] = mapped_column(Date, nullable=False)
    exception_type: Mapped[str] = mapped_column(String(20), nullable=False)
    new_start_time: Mapped[time | None] = mapped_column(Time)
    new_end_time: Mapped[time | None] = mapped_column(Time)
    reason: Mapped[str] = mapped_column(Text, nullable=False)
    created_by: Mapped[int | None] = mapped_column(
        BigInteger, ForeignKey("users.id")
    )
    created_at: Mapped[datetime | None] = mapped_column(
        DateTime, server_default=func.now()
    )

    __table_args__ = (
        UniqueConstraint(
            "timetable_id",
            "exception_date",
            name="class_schedule_exceptions_timetable_date_key"
        ),
        CheckConstraint(
            "exception_type IN ('cancelled', 'rescheduled')",
            name="class_schedule_exceptions_type_check"
        ),
        CheckConstraint(
            "(exception_type = 'cancelled' "
            "AND new_start_time IS NULL AND new_end_time IS NULL) "
            "OR "
            "(exception_type = 'rescheduled' "
            "AND new_start_time IS NOT NULL "
            "AND new_end_time IS NOT NULL "
            "AND new_end_time > new_start_time)",
            name="class_schedule_exceptions_time_check"
        ),
    )


class AttendanceSession(Base):
    __tablename__ = "attendance_sessions"

    id: Mapped[int] = mapped_column(
        BigInteger, Identity(always=True), primary_key=True
    )
    course_offering_id: Mapped[int] = mapped_column(
        BigInteger, ForeignKey("course_offerings.id"), nullable=False
    )
    created_by: Mapped[int | None] = mapped_column(
        BigInteger, ForeignKey("teachers.id")
    )
    device_id: Mapped[int | None] = mapped_column(
        BigInteger, ForeignKey("attendance_devices.id")
    )
    session_date: Mapped[date] = mapped_column(Date, nullable=False)
    start_time: Mapped[datetime] = mapped_column(DateTime, nullable=False)
    end_time: Mapped[datetime | None] = mapped_column(DateTime)
    status: Mapped[str | None] = mapped_column(
        String(20), server_default="scheduled"
    )
    verification_method: Mapped[str | None] = mapped_column(
        String(30), server_default="face"
    )
    created_at: Mapped[datetime | None] = mapped_column(
        DateTime, server_default=func.now()
    )
    timetable_id: Mapped[int | None] = mapped_column(
        BigInteger, ForeignKey("class_timetable.id")
    )
    grace_period_minutes: Mapped[int] = mapped_column(
        SmallInteger, nullable=False, server_default="15"
    )
    creation_source: Mapped[str] = mapped_column(
        String(20), nullable=False, server_default="teacher"
    )

    __table_args__ = (
        UniqueConstraint(
            "timetable_id",
            "session_date",
            name="attendance_sessions_timetable_date_key"
        ),
        CheckConstraint(
            "status IN ('scheduled', 'active', 'completed', 'cancelled')",
            name="attendance_sessions_status_check"
        ),
        CheckConstraint(
            "verification_method IN ('face', 'manual', 'qr')",
            name="attendance_sessions_verification_method_check"
        ),
        CheckConstraint(
            "end_time IS NULL OR end_time >= start_time",
            name="attendance_sessions_time_check"
        ),
        CheckConstraint(
            "(creation_source = 'system' AND created_by IS NULL) "
            "OR "
            "(creation_source = 'teacher' AND created_by IS NOT NULL)",
            name="attendance_sessions_creation_source_check"
        ),
        CheckConstraint(
            "creation_source IN ('teacher', 'system')",
            name="attendance_sessions_source_check"
        ),
        CheckConstraint(
            "grace_period_minutes >= 0",
            name="attendance_sessions_grace_check"
        ),
    )


class AttendanceRecord(Base):
    __tablename__ = "attendance_records"

    id: Mapped[int] = mapped_column(
        BigInteger, Identity(always=True), primary_key=True
    )
    attendance_session_id: Mapped[int] = mapped_column(
        BigInteger, ForeignKey("attendance_sessions.id"), nullable=False
    )
    student_id: Mapped[int] = mapped_column(
        BigInteger, ForeignKey("students.id"), nullable=False
    )
    verification_attempt_id: Mapped[int | None] = mapped_column(BigInteger)
    status: Mapped[str] = mapped_column(String(20), nullable=False)
    attendance_method: Mapped[str] = mapped_column(
        String(20), nullable=False
    )
    marked_at: Mapped[datetime] = mapped_column(DateTime, nullable=False)
    marked_by: Mapped[int | None] = mapped_column(
        BigInteger, ForeignKey("users.id")
    )
    remarks: Mapped[str | None] = mapped_column(Text)
    created_at: Mapped[datetime | None] = mapped_column(
        DateTime, server_default=func.now()
    )
    manual_review_status: Mapped[str] = mapped_column(
        String(20), nullable=False, server_default="not_required"
    )

    __table_args__ = (
        UniqueConstraint(
            "attendance_session_id",
            "student_id",
            name="attendance_records_session_student_key"
        ),
        UniqueConstraint(
            "id",
            "student_id",
            name="attendance_records_id_student_key"
        ),
        ForeignKeyConstraint(
            [
                "verification_attempt_id",
                "student_id",
                "attendance_session_id",
            ],
            [
                "face_verification_attempts.id",
                "face_verification_attempts.student_id",
                "face_verification_attempts.attendance_session_id",
            ],
            name="attendance_verification_consistency_fk"
        ),
        CheckConstraint(
            "status IN ('present', 'absent', 'late', 'excused')",
            name="attendance_records_status_check"
        ),
        CheckConstraint(
            "attendance_method IN ('face', 'manual', 'qr', 'system')",
            name="attendance_records_method_check"
        ),
        CheckConstraint(
            "manual_review_status IN "
            "('not_required', 'pending', 'reviewed', 'disputed')",
            name="attendance_records_review_status_check"
        ),
    )


class ManualAttendanceLog(Base):
    __tablename__ = "manual_attendance_logs"

    id: Mapped[int] = mapped_column(
        BigInteger, Identity(always=True), primary_key=True
    )
    attendance_record_id: Mapped[int] = mapped_column(
        BigInteger, nullable=False
    )
    student_id: Mapped[int] = mapped_column(
        BigInteger, ForeignKey("students.id"), nullable=False
    )
    teacher_id: Mapped[int] = mapped_column(
        BigInteger, ForeignKey("teachers.id"), nullable=False
    )
    reason_code: Mapped[str] = mapped_column(String(50), nullable=False)
    explanation: Mapped[str] = mapped_column(Text, nullable=False)
    review_status: Mapped[str] = mapped_column(
        String(20), nullable=False, server_default="pending"
    )
    reviewed_by: Mapped[int | None] = mapped_column(
        BigInteger, ForeignKey("users.id")
    )
    reviewed_at: Mapped[datetime | None] = mapped_column(DateTime)
    created_at: Mapped[datetime | None] = mapped_column(
        DateTime, server_default=func.now()
    )

    __table_args__ = (
        ForeignKeyConstraint(
            ["attendance_record_id", "student_id"],
            ["attendance_records.id", "attendance_records.student_id"],
            name="manual_logs_record_student_fk"
        ),
        CheckConstraint(
            "review_status IN ('pending', 'reviewed', 'disputed')",
            name="manual_logs_review_status_check"
        ),
        CheckConstraint(
            "(review_status = 'pending' "
            "AND reviewed_by IS NULL AND reviewed_at IS NULL) "
            "OR "
            "(review_status IN ('reviewed', 'disputed') "
            "AND reviewed_by IS NOT NULL AND reviewed_at IS NOT NULL)",
            name="manual_review_fields_check"
        ),
    )
