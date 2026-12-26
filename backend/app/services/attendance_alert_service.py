from datetime import datetime
from decimal import Decimal
from zoneinfo import ZoneInfo

from sqlalchemy.orm import Session

from app.models.users import Student, Teacher, User
from app.models.academics import CourseOffering, Course
from app.models.system import Notification, EmailAlertLog

from app.services.attendance_report_service import (
    get_attendance_reports,
)


TIMEZONE = ZoneInfo("Asia/Karachi")


def generate_low_attendance_alerts(db: Session) -> dict:
    reports = get_attendance_reports(db)

    created_alerts = 0
    recovered_alerts = 0
    already_below = 0

    now = datetime.now(TIMEZONE).replace(tzinfo=None)

    for report in reports:
        student_id = report["student_id"]
        offering_id = report["course_offering_id"]

        latest_log = (
            db.query(EmailAlertLog)
            .filter(
                EmailAlertLog.student_id == student_id,
                EmailAlertLog.course_offering_id == offering_id
            )
            .order_by(
                EmailAlertLog.created_at.desc(),
                EmailAlertLog.id.desc()
            )
            .first()
        )

        percentage = Decimal(
            str(report["attendance_percentage"])
        )

        threshold = Decimal(
            str(report["attendance_threshold"])
        )

        below_threshold = percentage < threshold

        # Attendance recovered: close the previous alert cycle.
        if not below_threshold:
            if latest_log and latest_log.recovered_at is None:
                latest_log.recovered_at = now
                latest_log.updated_at = now
                recovered_alerts += 1

            continue

        # Still below threshold: do not create duplicates.
        if latest_log and latest_log.recovered_at is None:
            already_below += 1
            continue

        student = (
            db.query(Student)
            .filter(Student.id == student_id)
            .first()
        )

        offering = (
            db.query(CourseOffering)
            .filter(CourseOffering.id == offering_id)
            .first()
        )

        if not student or not offering:
            continue

        student_user = (
            db.query(User)
            .filter(User.id == student.user_id)
            .first()
        )

        teacher = (
            db.query(Teacher)
            .filter(Teacher.id == offering.teacher_id)
            .first()
        )

        course = (
            db.query(Course)
            .filter(Course.id == offering.course_id)
            .first()
        )

        course_name = (
            course.course_name if course else "your course"
        )

        # New alert cycle: create a new email log.
        email_log = EmailAlertLog(
            student_id=student_id,
            course_offering_id=offering_id,
            attendance_percentage=percentage,
            attendance_threshold=threshold,
            email_status="pending",
            retry_count=0,
            created_at=now
        )

        db.add(email_log)

        if student_user:
            db.add(
                Notification(
                    user_id=student_user.id,
                    title="Low Attendance Warning",
                    message=(
                        f"Your attendance in {course_name} is "
                        f"{percentage}%. The required threshold is "
                        f"{threshold}%. Please improve your attendance."
                    ),
                    notification_type="low_attendance",
                    is_read=False
                )
            )

        if teacher:
            db.add(
                Notification(
                    user_id=teacher.user_id,
                    title="Student Below Attendance Threshold",
                    message=(
                        f"{report['student_name']} "
                        f"({report['registration_number']}) has "
                        f"{percentage}% attendance in {course_name}. "
                        f"The required threshold is {threshold}%."
                    ),
                    notification_type="low_attendance",
                    is_read=False
                )
            )

        created_alerts += 1

    db.commit()

    return {
        "created_alerts": created_alerts,
        "recovered_alerts": recovered_alerts,
        "already_below_threshold": already_below
    }