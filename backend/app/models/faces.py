from datetime import datetime
from decimal import Decimal

from sqlalchemy import (
    BigInteger,
    Boolean,
    CheckConstraint,
    DateTime,
    ForeignKey,
    ForeignKeyConstraint,
    Identity,
    Index,
    Numeric,
    String,
    Text,
    UniqueConstraint,
    func,
    text,
)
from sqlalchemy.dialects.postgresql import BYTEA
from sqlalchemy.orm import Mapped, mapped_column

from app.models.base import Base


class FaceProfile(Base):
    __tablename__ = "face_profiles"

    id: Mapped[int] = mapped_column(
        BigInteger, Identity(always=True), primary_key=True
    )
    student_id: Mapped[int] = mapped_column(
        BigInteger, ForeignKey("students.id"), unique=True, nullable=False
    )
    registration_status: Mapped[str | None] = mapped_column(
        String(20), server_default="pending"
    )
    registered_at: Mapped[datetime | None] = mapped_column(DateTime)
    last_updated_at: Mapped[datetime | None] = mapped_column(
        DateTime, server_default=func.now()
    )

    __table_args__ = (
        CheckConstraint(
            "registration_status IN "
            "('pending', 'verified', 'rejected', 'disabled')",
            name="face_profiles_registration_status_check"
        ),
        UniqueConstraint(
            "id", "student_id",
            name="face_profiles_id_student_id_key"
        ),
    )


class FaceSample(Base):
    __tablename__ = "face_samples"

    id: Mapped[int] = mapped_column(
        BigInteger, Identity(always=True), primary_key=True
    )
    face_profile_id: Mapped[int] = mapped_column(
        BigInteger, ForeignKey("face_profiles.id"), nullable=False
    )
    image_path: Mapped[str] = mapped_column(Text, nullable=False)
    image_hash: Mapped[str | None] = mapped_column(String(128))
    quality_score: Mapped[Decimal | None] = mapped_column(Numeric(6, 5))
    captured_at: Mapped[datetime | None] = mapped_column(
        DateTime, server_default=func.now()
    )
    processing_status: Mapped[str | None] = mapped_column(
        String(20), server_default="pending"
    )

    __table_args__ = (
        CheckConstraint(
            "quality_score IS NULL OR "
            "quality_score BETWEEN 0 AND 1",
            name="face_samples_quality_check"
        ),
        CheckConstraint(
            "processing_status IN ('pending', 'processed', 'rejected')",
            name="face_samples_processing_status_check"
        ),
    )


class FaceEmbedding(Base):
    __tablename__ = "face_embeddings"

    id: Mapped[int] = mapped_column(
        BigInteger, Identity(always=True), primary_key=True
    )
    face_profile_id: Mapped[int] = mapped_column(
        BigInteger, ForeignKey("face_profiles.id"), nullable=False
    )
    embedding_data: Mapped[bytes] = mapped_column(BYTEA, nullable=False)
    model_name: Mapped[str] = mapped_column(String(100), nullable=False)
    model_version: Mapped[str | None] = mapped_column(String(50))
    is_active: Mapped[bool] = mapped_column(
        Boolean, nullable=False, server_default="true"
    )
    created_at: Mapped[datetime | None] = mapped_column(
        DateTime, server_default=func.now()
    )
    face_sample_id: Mapped[int | None] = mapped_column(
        BigInteger, ForeignKey("face_samples.id")
    )

    __table_args__ = (
        Index(
            "idx_one_active_embedding_per_profile",
            "face_profile_id",
            unique=True,
            postgresql_where=text("is_active = TRUE")
        ),
    )


class FaceVerificationAttempt(Base):
    __tablename__ = "face_verification_attempts"

    id: Mapped[int] = mapped_column(
        BigInteger, Identity(always=True), primary_key=True
    )
    student_id: Mapped[int] = mapped_column(
        BigInteger, ForeignKey("students.id"), nullable=False
    )
    face_profile_id: Mapped[int] = mapped_column(
        BigInteger, ForeignKey("face_profiles.id"), nullable=False
    )
    attendance_session_id: Mapped[int] = mapped_column(
        BigInteger, ForeignKey("attendance_sessions.id"), nullable=False
    )
    device_id: Mapped[int | None] = mapped_column(
        BigInteger, ForeignKey("attendance_devices.id")
    )
    similarity_score: Mapped[Decimal | None] = mapped_column(Numeric(6, 5))
    is_match: Mapped[bool | None] = mapped_column(
        Boolean, server_default="false"
    )
    liveness_passed: Mapped[bool | None] = mapped_column(Boolean)
    result: Mapped[str] = mapped_column(String(30), nullable=False)
    attempted_at: Mapped[datetime | None] = mapped_column(
        DateTime, server_default=func.now()
    )

    __table_args__ = (
        CheckConstraint(
            "similarity_score IS NULL OR "
            "similarity_score BETWEEN 0 AND 1",
            name="face_verification_similarity_check"
        ),
        ForeignKeyConstraint(
            ["face_profile_id", "student_id"],
            ["face_profiles.id", "face_profiles.student_id"],
            name="face_attempt_profile_student_fk"
        ),
        UniqueConstraint(
            "id",
            "student_id",
            "attendance_session_id",
            name="face_attempt_id_student_session_unique"
        ),
    )


class FaceEvaluationResult(Base):
    __tablename__ = "face_evaluation_results"

    id: Mapped[int] = mapped_column(
        BigInteger, Identity(always=True), primary_key=True
    )
    test_type: Mapped[str] = mapped_column(String(20), nullable=False)
    expected_student_id: Mapped[int | None] = mapped_column(
        BigInteger, ForeignKey("students.id")
    )
    predicted_student_id: Mapped[int | None] = mapped_column(
        BigInteger, ForeignKey("students.id")
    )
    similarity_score: Mapped[Decimal | None] = mapped_column(Numeric(6, 5))
    threshold_used: Mapped[Decimal] = mapped_column(
        Numeric(6, 5), nullable=False
    )
    is_correct: Mapped[bool] = mapped_column(Boolean, nullable=False)
    test_image_reference: Mapped[str | None] = mapped_column(Text)
    tested_at: Mapped[datetime | None] = mapped_column(
        DateTime, server_default=func.now()
    )

    __table_args__ = (
        CheckConstraint(
            "test_type IN ('genuine', 'impostor')",
            name="face_evaluation_test_type_check"
        ),
        CheckConstraint(
            "(similarity_score IS NULL OR "
            "similarity_score BETWEEN 0 AND 1) "
            "AND threshold_used BETWEEN 0 AND 1",
            name="face_evaluation_score_check"
        ),
    )



from datetime import datetime

from sqlalchemy import (
    BigInteger,
    DateTime,
    ForeignKey,
    String,
    func,
)
from sqlalchemy.orm import Mapped, mapped_column


class FaceLivenessChallenge(Base):
    __tablename__ = "face_liveness_challenges"

    id: Mapped[str] = mapped_column(
        String(64),
        primary_key=True
    )

    student_id: Mapped[int] = mapped_column(
        BigInteger,
        ForeignKey("students.id"),
        nullable=False
    )

    action: Mapped[str] = mapped_column(
        String(50),
        nullable=False
    )

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        nullable=False,
        server_default=func.now()
    )

    expires_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        nullable=False
    )

    used_at: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True),
        nullable=True
    )