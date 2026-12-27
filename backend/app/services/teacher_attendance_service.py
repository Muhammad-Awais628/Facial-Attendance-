from datetime import datetime
from zoneinfo import ZoneInfo
from fastapi import HTTPException
from sqlalchemy.orm import Session
from sqlalchemy.exc import IntegrityError
from app.models.users import User, Teacher, Student
from app.models.academics import Enrollment, CourseOffering
from app.models.attendance import (
    AttendanceSession,
    AttendanceRecord,
    ManualAttendanceLog
)
from app.models.system import Notification, AuditLog


PAKISTAN_TIMEZONE = ZoneInfo("Asia/Karachi")


def pakistan_now():
    return datetime.now(PAKISTAN_TIMEZONE).replace(tzinfo=None)


def get_teacher_profile(
    db: Session,
    current_user: User
):
    teacher = db.query(Teacher).filter(
        Teacher.user_id == current_user.id
    ).first()

    if not teacher:
        raise HTTPException(
            status_code=404,
            detail="Teacher profile not found."
        )

    return teacher


def get_teacher_session(
    db: Session,
    teacher: Teacher,
    session_id: int
):
    session = db.query(
        AttendanceSession
    ).join(
        CourseOffering,
        CourseOffering.id == AttendanceSession.course_offering_id
    ).filter(
        AttendanceSession.id == session_id,
        CourseOffering.teacher_id == teacher.id
    ).first()

    if not session:
        raise HTTPException(
            status_code=404,
            detail="Session not found or not assigned to this teacher."
        )

    if session.status == "cancelled":
        raise HTTPException(
            status_code=400,
            detail="Cancelled sessions cannot be managed."
        )

    return session


def get_enrolled_student(
    db: Session,
    session: AttendanceSession,
    student_id: int
):
    student = db.query(Student).filter(
        Student.id == student_id,
        Student.enrollment_status == "active"
    ).first()

    if not student:
        raise HTTPException(
            status_code=404,
            detail="Active student profile not found."
        )

    enrollment = db.query(Enrollment).filter(
        Enrollment.student_id == student.id,
        Enrollment.course_offering_id == session.course_offering_id,
        Enrollment.status == "active"
    ).first()

    if not enrollment:
        raise HTTPException(
            status_code=403,
            detail="Student is not enrolled in this course."
        )

    return student


def mark_manual_attendance(
    db: Session,
    current_user: User,
    session_id: int,
    student_id: int,
    status: str,
    reason_code: str,
    explanation: str
):
    teacher = get_teacher_profile(
        db,
        current_user
    )

    session = get_teacher_session(
        db,
        teacher,
        session_id
    )

    if session.status == "scheduled":
        raise HTTPException(
            status_code=400,
            detail="This lecture has not started yet."
        )

    student = get_enrolled_student(
        db,
        session,
        student_id
    )

    allowed_statuses = [
        "present",
        "late",
        "absent",
        "excused"
    ]

    if status not in allowed_statuses:
        raise HTTPException(
            status_code=400,
            detail="Invalid attendance status."
        )

    if not reason_code.strip():
        raise HTTPException(
            status_code=400,
            detail="Reason code is required."
        )

    if len(explanation.strip()) < 10:
        raise HTTPException(
            status_code=400,
            detail="Explanation must contain at least 10 characters."
        )

    existing = db.query(AttendanceRecord).filter(
        AttendanceRecord.attendance_session_id == session.id,
        AttendanceRecord.student_id == student.id
    ).first()

    # Only the automatic "system" absence may be corrected.
    if existing and existing.attendance_method != "system":
        raise HTTPException(
            status_code=409,
            detail="Attendance already exists. Duplicate marking is not allowed."
        )

    record = existing or AttendanceRecord(
        attendance_session_id=session.id,
        student_id=student.id
    )
    record.verification_attempt_id = None
    record.status = status
    record.attendance_method = "manual"
    record.marked_at = pakistan_now()
    record.marked_by = current_user.id
    record.remarks = explanation.strip()
    record.manual_review_status = "pending"

    try:
        db.add(record)
        db.flush()

        manual_log = ManualAttendanceLog(
            attendance_record_id=record.id,
            student_id=student.id,
            teacher_id=teacher.id,
            reason_code=reason_code.strip(),
            explanation=explanation.strip(),
            review_status="pending"
        )

        db.add(manual_log)

        admins = db.query(User).filter(
            User.role == "admin",
            User.is_active.is_(True)
        ).all()

        for admin in admins:
            db.add(
                Notification(
                    user_id=admin.id,
                    title="Manual Attendance Requires Review",
                    message=(
                        f"Teacher {current_user.full_name} manually marked "
                        f"student ID {student.id} as {status} in session "
                        f"{session.id}. Reason: {reason_code}. "
                        "Admin review is pending."
                    ),
                    notification_type="manual_attendance_review",
                    is_read=False
                )
            )

        db.add(
            AuditLog(
                user_id=current_user.id,
                action="teacher_manual_attendance_marked",
                entity_type="attendance_record",
                entity_id=record.id,
                details={
                    "session_id": session.id,
                    "student_id": student.id,
                    "status": status,
                    "reason_code": reason_code,
                    "manual_log_id": manual_log.id
                }
            )
        )

        db.commit()
        db.refresh(record)
        db.refresh(manual_log)

        return record, manual_log

    except IntegrityError:
        db.rollback()
        raise HTTPException(
            status_code=409,
            detail="Attendance already exists or a database constraint was violated."
        )

    except Exception:
        db.rollback()
        raise