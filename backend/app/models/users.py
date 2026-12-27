
from datetime import date, datetime

from sqlalchemy import (
    BigInteger,
    Boolean,
    CheckConstraint,
    Date,
    DateTime,
    ForeignKey,
    Identity,
    String,
    Text,
    func,
)
from sqlalchemy.orm import Mapped, mapped_column

from app.models.base import Base


class User(Base):
    __tablename__ = "users"

    id: Mapped[int] = mapped_column(
        BigInteger, Identity(always=True), primary_key=True
    )

    full_name: Mapped[str] = mapped_column(String(100), nullable=False)
    email: Mapped[str] = mapped_column(String(150), unique=True, nullable=False)
    password_hash: Mapped[str] = mapped_column(Text, nullable=False)
    role: Mapped[str] = mapped_column(String(20), nullable=False)

    # Account status
    is_active: Mapped[bool] = mapped_column(
        Boolean,
        nullable=False,
        server_default="true"
    )

    phone: Mapped[str | None] = mapped_column(String(20))
    profile_image: Mapped[str | None] = mapped_column(Text)

    # Token version for logout/token invalidation
    token_version: Mapped[int] = mapped_column(
        nullable=False,
        server_default="0"
    )

    created_at: Mapped[datetime | None] = mapped_column(
        DateTime, server_default=func.now()
    )

    updated_at: Mapped[datetime | None] = mapped_column(
        DateTime, server_default=func.now()
    )

    __table_args__ = (
        CheckConstraint(
            "role IN ('admin', 'teacher', 'student')",
            name="users_role_check"
        ),
        CheckConstraint(
            "email = LOWER(email)",
            name="users_email_lowercase"
        ),
    )
    

class Student(Base):
    __tablename__ = "students"

    id: Mapped[int] = mapped_column(
        BigInteger, Identity(always=True), primary_key=True
    )
    user_id: Mapped[int] = mapped_column(
        BigInteger, ForeignKey("users.id"), unique=True, nullable=False
    )
    registration_number: Mapped[str] = mapped_column(
        String(50), unique=True, nullable=False
    )
    department_id: Mapped[int | None] = mapped_column(
        BigInteger, ForeignKey("departments.id")
    )
    program_id: Mapped[int | None] = mapped_column(
        BigInteger, ForeignKey("programs.id")
    )
    section_id: Mapped[int | None] = mapped_column(
        BigInteger, ForeignKey("class_sections.id")
    )
    admission_date: Mapped[date | None] = mapped_column(Date)
    enrollment_status: Mapped[str] = mapped_column(
        String(20), nullable=False, server_default="active"
    )

    __table_args__ = (
        CheckConstraint(
            "enrollment_status IN "
            "('active', 'graduated', 'suspended', 'withdrawn')",
            name="students_enrollment_status_check"
        ),
        CheckConstraint(
            "registration_number = UPPER(registration_number)",
            name="students_registration_uppercase"
        ),
    )


class Teacher(Base):
    __tablename__ = "teachers"

    id: Mapped[int] = mapped_column(
        BigInteger, Identity(always=True), primary_key=True
    )
    user_id: Mapped[int] = mapped_column(
        BigInteger, ForeignKey("users.id"), unique=True, nullable=False
    )
    employee_id: Mapped[str] = mapped_column(
        String(50), unique=True, nullable=False
    )
    department_id: Mapped[int] = mapped_column(
        BigInteger, ForeignKey("departments.id"), nullable=False
    )
    designation: Mapped[str | None] = mapped_column(String(100))
    joining_date: Mapped[date | None] = mapped_column(Date)
