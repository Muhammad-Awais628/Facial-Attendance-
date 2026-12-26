from decimal import Decimal
from sqlalchemy.orm import Session
from app.models.users import Student, Teacher, User
from app.models.academics import Enrollment, CourseOffering, Course
from app.models.system import Notification, EmailAlertLog

from app.services.attendance_report_service import (
    get_attendance_reports,
)


def generate_low_attendance_alerts(db: Session) -> dict:

    reports = get_attendance_reports(db)

    created_alerts = 0
    skipped_alerts = 0

    for report in reports:

        if not report["below_threshold"]:
            continue

        student_id = report["student_id"]
        offering_id = report["course_offering_id"]

        existing_log = (
            db.query(EmailAlertLog)
            .filter(
                EmailAlertLog.student_id == student_id,
                EmailAlertLog.course_offering_id == offering_id,
            )
            .first()
        )

        if existing_log:
            skipped_alerts += 1
            continue

        student = (
            db.query(Student)
            .filter(Student.id == student_id)
            .first()
        )

        if not student:
            continue

        offering = (
            db.query(CourseOffering)
            .filter(CourseOffering.id == offering_id)
            .first()
        )

        if not offering:
            continue

        course = (
            db.query(Course)
            .filter(Course.id == offering.course_id)
            .first()
        )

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

        percentage = Decimal(
            str(report["attendance_percentage"])
        )

        threshold = Decimal(
            str(report["attendance_threshold"])
        )

        course_name = (
            course.course_name if course else "your course"
        )

        # Create email alert log.
        email_log = EmailAlertLog(
            student_id=student_id,
            course_offering_id=offering_id,
            attendance_percentage=percentage,
            attendance_threshold=threshold,
            email_status="pending",
        )

        db.add(email_log)

        # Notify student.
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
                    is_read=False,
                )
            )

        # Notify assigned teacher.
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
                    is_read=False,
                )
            )

        created_alerts += 1

    db.commit()

    return {
        "created_alerts": created_alerts,
        "skipped_existing_alerts": skipped_alerts,
    }