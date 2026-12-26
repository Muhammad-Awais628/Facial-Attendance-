
from datetime import date, datetime

from sqlalchemy import (
    BigInteger,
    CheckConstraint,
    Date,
    DateTime,
    ForeignKey,
    Identity,
    Integer,
    Numeric,
    String,
    Text,
    UniqueConstraint,
    func,
)

from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.orm import Mapped, mapped_column

from app.models.base import Base


class Department(Base):
    __tablename__ = "departments"

    id: Mapped[int] = mapped_column(
        BigInteger,
        Identity(always=True),
        primary_key=True
    )

    department_name: Mapped[str] = mapped_column(
        String(100),
        unique=True,
        nullable=False
    )

    department_code: Mapped[str] = mapped_column(
        String(20),
        unique=True,
        nullable=False
    )

    created_at: Mapped[datetime | None] = mapped_column(
        DateTime,
        server_default=func.now()
    )


class AcademicTerm(Base):
    __tablename__ = "academic_terms"

    id: Mapped[int] = mapped_column(
        BigInteger,
        Identity(always=True),
        primary_key=True
    )

    term_name: Mapped[str] = mapped_column(
        String(50),
        nullable=False
    )

    start_date: Mapped[date] = mapped_column(
        Date,
        nullable=False
    )

    end_date: Mapped[date] = mapped_column(
        Date,
        nullable=False
    )

    status: Mapped[str | None] = mapped_column(
        String(20),
        server_default="upcoming"
    )

    __table_args__ = (
        CheckConstraint(
            "status IN ('upcoming', 'active', 'completed')",
            name="academic_terms_status_check"
        ),
        CheckConstraint(
            "end_date >= start_date",
            name="academic_terms_date_check"
        ),
    )


class Program(Base):
    __tablename__ = "programs"

    id: Mapped[int] = mapped_column(
        BigInteger,
        Identity(always=True),
        primary_key=True
    )

    program_name: Mapped[str] = mapped_column(
        String(100),
        nullable=False
    )

    program_code: Mapped[str] = mapped_column(
        String(20),
        unique=True,
        nullable=False
    )

    department_id: Mapped[int] = mapped_column(
        BigInteger,
        ForeignKey("departments.id"),
        nullable=False
    )

    duration_years: Mapped[int | None] = mapped_column(
        Integer
    )

    __table_args__ = (
        CheckConstraint(
            "duration_years > 0",
            name="programs_duration_check"
        ),
    )


class ClassSection(Base):
    __tablename__ = "class_sections"

    id: Mapped[int] = mapped_column(
        BigInteger,
        Identity(always=True),
        primary_key=True
    )

    section_name: Mapped[str] = mapped_column(
        String(30),
        nullable=False
    )

    program_id: Mapped[int] = mapped_column(
        BigInteger,
        ForeignKey("programs.id"),
        nullable=False
    )

    semester_number: Mapped[int] = mapped_column(
        Integer,
        nullable=False
    )

    academic_term_id: Mapped[int | None] = mapped_column(
        BigInteger,
        ForeignKey("academic_terms.id")
    )

    __table_args__ = (
        CheckConstraint(
            "semester_number > 0",
            name="class_sections_semester_check"
        ),
        UniqueConstraint(
            "section_name",
            "program_id",
            "academic_term_id",
            name="class_sections_section_program_term_key"
        ),
    )


class Course(Base):
    __tablename__ = "courses"

    id: Mapped[int] = mapped_column(
        BigInteger,
        Identity(always=True),
        primary_key=True
    )

    course_code: Mapped[str] = mapped_column(
        String(30),
        unique=True,
        nullable=False
    )

    course_name: Mapped[str] = mapped_column(
        String(100),
        nullable=False
    )

    credit_hours: Mapped[int] = mapped_column(
        Integer,
        nullable=False
    )

    department_id: Mapped[int | None] = mapped_column(
        BigInteger,
        ForeignKey("departments.id")
    )

    description: Mapped[str | None] = mapped_column(
        Text
    )

    __table_args__ = (
        CheckConstraint(
            "credit_hours > 0",
            name="courses_credit_hours_check"
        ),
    )


class CourseOffering(Base):
    __tablename__ = "course_offerings"

    id: Mapped[int] = mapped_column(
        BigInteger,
        Identity(always=True),
        primary_key=True
    )

    course_id: Mapped[int] = mapped_column(
        BigInteger,
        ForeignKey("courses.id"),
        nullable=False
    )

    teacher_id: Mapped[int] = mapped_column(
        BigInteger,
        ForeignKey("teachers.id"),
        nullable=False
    )

    section_id: Mapped[int] = mapped_column(
        BigInteger,
        ForeignKey("class_sections.id"),
        nullable=False
    )

    academic_term_id: Mapped[int] = mapped_column(
        BigInteger,
        ForeignKey("academic_terms.id"),
        nullable=False
    )

    classroom: Mapped[str | None] = mapped_column(
        String(50)
    )

    schedule: Mapped[dict | None] = mapped_column(
        JSONB
    )

    attendance_threshold: Mapped[float] = mapped_column(
        Numeric(5, 2),
        nullable=False,
        server_default="75.00"
    )

    created_at: Mapped[datetime | None] = mapped_column(
        DateTime,
        server_default=func.now()
    )

    __table_args__ = (
        CheckConstraint(
            "attendance_threshold >= 0 AND attendance_threshold <= 100",
            name="course_offerings_attendance_threshold_check"
        ),
    )


class Enrollment(Base):
    __tablename__ = "enrollments"

    id: Mapped[int] = mapped_column(
        BigInteger,
        Identity(always=True),
        primary_key=True
    )

    student_id: Mapped[int] = mapped_column(
        BigInteger,
        ForeignKey("students.id"),
        nullable=False
    )

    course_offering_id: Mapped[int] = mapped_column(
        BigInteger,
        ForeignKey("course_offerings.id"),
        nullable=False
    )

    enrollment_date: Mapped[date | None] = mapped_column(
        Date,
        server_default=func.current_date()
    )

    status: Mapped[str | None] = mapped_column(
        String(20),
        server_default="active"
    )

    __table_args__ = (
        UniqueConstraint(
            "student_id",
            "course_offering_id",
            name="enrollments_student_offering_key"
        ),
        CheckConstraint(
            "status IN ('active', 'dropped', 'completed')",
            name="enrollments_status_check"
        ),
    )
