from datetime import date
from sqlalchemy.orm import Session
from sqlalchemy.exc import IntegrityError
from app.models.attendance import AttendanceSession, AttendanceRecord
from app.models.academics import Enrollment


def mark_absent_for_completed_sessions(
    db: Session,
    target_date: date
) -> int:
    """
    Mark active enrolled students absent when their
    scheduled lecture has completed.

    Existing records are never overwritten.
    Cancelled sessions are ignored.
    """

    sessions = db.query(AttendanceSession).filter(
        AttendanceSession.session_date == target_date,
        AttendanceSession.status == "completed",
        AttendanceSession.end_time.is_not(None)
    ).all()

    created_count = 0

    for session in sessions:

        enrollments = db.query(Enrollment).filter(
            Enrollment.course_offering_id == session.course_offering_id,
            Enrollment.status == "active",
            Enrollment.enrollment_date <= session.session_date
        ).all()

        for enrollment in enrollments:

            existing = db.query(AttendanceRecord).filter(
                AttendanceRecord.attendance_session_id == session.id,
                AttendanceRecord.student_id == enrollment.student_id
            ).first()

            if existing:
                continue

            record = AttendanceRecord(
                attendance_session_id=session.id,
                student_id=enrollment.student_id,
                verification_attempt_id=None,
                status="absent",
                attendance_method="system",
                marked_at=session.end_time,
                marked_by=None,
                remarks="Automatically marked absent after lecture completion.",
                manual_review_status="not_required"
            )

            try:
                db.add(record)
                db.commit()
                created_count += 1

            except IntegrityError:
                db.rollback()

    return created_count


def run_automatic_absence_for_today(db: Session) -> int:
    from app.services.timetable_scheduler import get_pakistan_today

    return mark_absent_for_completed_sessions(
        db,
        get_pakistan_today()
    )