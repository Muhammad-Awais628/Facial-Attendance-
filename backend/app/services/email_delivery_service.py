import smtplib
from datetime import datetime, timedelta
from email.message import EmailMessage
from zoneinfo import ZoneInfo

from sqlalchemy.orm import Session

from app.config.settings import settings
from app.models.system import EmailAlertLog
from app.models.users import Student, User
from app.models.academics import CourseOffering, Course


TIMEZONE = ZoneInfo("Asia/Karachi")

RETRY_DELAYS = [5, 15, 60, 360, 1440]


def send_university_email(
    recipient: str,
    subject: str,
    body: str
):
    if not settings.SMTP_USERNAME or not settings.SMTP_PASSWORD:
        raise ValueError("SMTP credentials are not configured.")

    message = EmailMessage()
    message["Subject"] = subject
    message["From"] = (
        f"{settings.SMTP_FROM_NAME} "
        f"<{settings.SMTP_FROM_EMAIL}>"
    )
    message["To"] = recipient
    message.set_content(body)

    if settings.SMTP_USE_SSL:
        with smtplib.SMTP_SSL(
            settings.SMTP_HOST,
            settings.SMTP_PORT,
            timeout=settings.SMTP_TIMEOUT
        ) as server:
            server.login(
                settings.SMTP_USERNAME,
                settings.SMTP_PASSWORD
            )
            server.send_message(message)

    else:
        with smtplib.SMTP(
            settings.SMTP_HOST,
            settings.SMTP_PORT,
            timeout=settings.SMTP_TIMEOUT
        ) as server:
            server.ehlo()

            if settings.SMTP_USE_TLS:
                server.starttls()
                server.ehlo()

            server.login(
                settings.SMTP_USERNAME,
                settings.SMTP_PASSWORD
            )
            server.send_message(message)


def process_pending_emails(db: Session) -> dict:
    now = datetime.now(TIMEZONE).replace(tzinfo=None)

    pending_logs = (
        db.query(EmailAlertLog)
        .filter(
            EmailAlertLog.email_status.in_(["pending", "failed"]),
            EmailAlertLog.retry_count < settings.EMAIL_MAX_RETRIES,
            EmailAlertLog.recovered_at.is_(None),
            (
                EmailAlertLog.next_retry_at.is_(None)
                | (EmailAlertLog.next_retry_at <= now)
            )
        )
        .order_by(EmailAlertLog.created_at.asc())
        .limit(100)
        .all()
    )

    sent_count = 0
    failed_count = 0

    for alert in pending_logs:
        student = (
            db.query(Student)
            .filter(Student.id == alert.student_id)
            .first()
        )

        offering = (
            db.query(CourseOffering)
            .filter(
                CourseOffering.id == alert.course_offering_id
            )
            .first()
        )

        if not student or not offering:
            alert.email_status = "failed"
            alert.last_error = "Student or course offering not found."
            alert.retry_count = settings.EMAIL_MAX_RETRIES
            alert.updated_at = now
            failed_count += 1
            continue

        user = (
            db.query(User)
            .filter(User.id == student.user_id)
            .first()
        )

        course = (
            db.query(Course)
            .filter(Course.id == offering.course_id)
            .first()
        )

        if not user or not user.email:
            alert.email_status = "failed"
            alert.last_error = "Student email address not found."
            alert.retry_count = settings.EMAIL_MAX_RETRIES
            alert.updated_at = now
            failed_count += 1
            continue

        course_name = (
            course.course_name if course else "your course"
        )

        subject = "FaceAttend - Low Attendance Warning"

        body = (
            f"Dear {user.full_name},\n\n"
            f"This is an automatic attendance warning from FaceAttend.\n\n"
            f"Course: {course_name}\n"
            f"Your attendance: {alert.attendance_percentage}%\n"
            f"Required attendance: {alert.attendance_threshold}%\n\n"
            "Your attendance is currently below the required "
            "course threshold. Please contact your teacher "
            "and improve your attendance.\n\n"
            "Regards,\n"
            "FaceAttend Attendance System University"
        )

        alert.last_attempt_at = now

        try:
            send_university_email(
                user.email,
                subject,
                body
            )

            alert.email_status = "sent"
            alert.sent_at = now
            alert.next_retry_at = None
            alert.last_error = None
            alert.updated_at = now

            sent_count += 1

        except Exception as error:
            alert.retry_count += 1
            alert.email_status = "failed"
            alert.last_error = str(error)[:2000]
            alert.updated_at = now

            if alert.retry_count < settings.EMAIL_MAX_RETRIES:
                delay_index = min(
                    alert.retry_count - 1,
                    len(RETRY_DELAYS) - 1
                )

                alert.next_retry_at = (
                    now + timedelta(
                        minutes=RETRY_DELAYS[delay_index]
                    )
                )
            else:
                alert.next_retry_at = None

            failed_count += 1

    db.commit()

    return {
        "processed": len(pending_logs),
        "sent": sent_count,
        "failed": failed_count
    }