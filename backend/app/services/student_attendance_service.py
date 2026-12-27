from datetime import datetime, timedelta
from zoneinfo import ZoneInfo

from fastapi import HTTPException
from sqlalchemy.orm import Session
from sqlalchemy import func
from sqlalchemy.exc import IntegrityError

from app.models.users import User, Student
from app.models.academics import (
    Enrollment,
    CourseOffering,
    Course
)
from app.models.attendance import (
    AttendanceSession,
    AttendanceRecord
)
from app.models.faces import FaceVerificationAttempt


PAKISTAN_TIMEZONE = ZoneInfo("Asia/Karachi")


def get_pakistan_now():
    return datetime.now(
        PAKISTAN_TIMEZONE
    ).replace(tzinfo=None)


def get_active_student(
    db: Session,
    current_user: User
):
    if current_user.role != "student":
        raise HTTPException(
            status_code=403,
            detail="Only students can mark their attendance."
        )

    if not current_user.is_active:
        raise HTTPException(
            status_code=403,
            detail="Your account is inactive."
        )

    student = db.query(Student).filter(
        Student.user_id == current_user.id
    ).first()

    if not student:
        raise HTTPException(
            status_code=404,
            detail="Student profile not found."
        )

    if student.enrollment_status != "active":
        raise HTTPException(
            status_code=403,
            detail="Your student enrollment is inactive."
        )

    return student


def get_active_enrollment(
    db: Session,
    student_id: int,
    course_offering_id: int
):
    enrollment = db.query(Enrollment).filter(
        Enrollment.student_id == student_id,
        Enrollment.course_offering_id == course_offering_id,
        Enrollment.status == "active"
    ).first()

    if not enrollment:
        raise HTTPException(
            status_code=403,
            detail="You are not actively enrolled in this course."
        )

    return enrollment


def get_active_session(
    db: Session,
    session_id: int
):
    session = db.query(AttendanceSession).filter(
        AttendanceSession.id == session_id,
        AttendanceSession.status == "active"
    ).first()

    if not session:
        raise HTTPException(
            status_code=404,
            detail="The attendance session is not active."
        )

    return session


def get_valid_verification_attempt(
    db: Session,
    attempt_id: int,
    student_id: int,
    session_id: int
):
    attempt = db.query(
        FaceVerificationAttempt
    ).filter(
        FaceVerificationAttempt.id == attempt_id,
        FaceVerificationAttempt.student_id == student_id,
        FaceVerificationAttempt.attendance_session_id == session_id,
        FaceVerificationAttempt.is_match.is_(True),
        FaceVerificationAttempt.liveness_passed.is_(True),
        FaceVerificationAttempt.result == "matched",
        FaceVerificationAttempt.attempted_at
        >= func.localtimestamp() - timedelta(minutes=2)
    ).first()

    if not attempt:
        raise HTTPException(
            status_code=403,
            detail=(
                "A successful face verification for this student "
                "and session is required."
            )
        )

    return attempt


def calculate_attendance_status(
    session: AttendanceSession,
    current_time: datetime
):
    if not session.end_time:
        raise HTTPException(
            status_code=400,
            detail="Session end time is not configured."
        )

    if current_time < session.start_time:
        raise HTTPException(
            status_code=400,
            detail="Attendance cannot be marked before the lecture starts."
        )

    if current_time >= session.end_time:
        raise HTTPException(
            status_code=400,
            detail="The lecture has ended. Attendance is closed."
        )

    grace_end = session.start_time + timedelta(
        minutes=session.grace_period_minutes
    )

    if current_time <= grace_end:
        return "present"

    return "late"


def mark_student_attendance(
    db: Session,
    current_user: User,
    session_id: int,
    verification_attempt_id: int
):
    student = get_active_student(
        db,
        current_user
    )

    session = get_active_session(
        db,
        session_id
    )

    get_active_enrollment(
        db,
        student.id,
        session.course_offering_id
    )

    attempt = get_valid_verification_attempt(
        db,
        verification_attempt_id,
        student.id,
        session.id
    )

    existing_record = db.query(
        AttendanceRecord
    ).filter(
        AttendanceRecord.attendance_session_id == session.id,
        AttendanceRecord.student_id == student.id
    ).first()

    if existing_record:
        raise HTTPException(
            status_code=409,
            detail="Attendance has already been marked for this session."
        )

    current_time = get_pakistan_now()

    attendance_status = calculate_attendance_status(
        session,
        current_time
    )

    record = AttendanceRecord(
        attendance_session_id=session.id,
        student_id=student.id,
        verification_attempt_id=attempt.id,
        status=attendance_status,
        attendance_method="face",
        marked_at=current_time,
        marked_by=current_user.id,
        remarks="Attendance marked after successful live face verification.",
        manual_review_status="not_required"
    )

    try:
        db.add(record)
        db.commit()
        db.refresh(record)

    except IntegrityError:
        db.rollback()

        raise HTTPException(
            status_code=409,
            detail="Attendance already exists or verification attempt is invalid."
        )

    return record