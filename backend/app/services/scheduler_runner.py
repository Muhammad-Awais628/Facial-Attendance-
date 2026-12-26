from zoneinfo import ZoneInfo

from apscheduler.schedulers.background import BackgroundScheduler

from app.database import SessionLocal

from app.services.timetable_scheduler import (
    run_scheduler_for_today
)

from app.services.automatic_absence_service import (
    run_automatic_absence_for_today
)

from app.services.attendance_alert_service import (
    generate_low_attendance_alerts
)

from app.services.email_delivery_service import (
    process_pending_emails
)


TIMEZONE = ZoneInfo("Asia/Karachi")

scheduler = BackgroundScheduler(timezone=TIMEZONE)


def attendance_scheduler_job():
    db = SessionLocal()

    try:
        # Phase 6: create and update today's sessions.
        run_scheduler_for_today(db)

        # Phase 10: mark remaining students absent
        # after completed sessions.
        run_automatic_absence_for_today(db)

    except Exception as error:
        print("FaceAttend attendance scheduler error:", error)

    finally:
        db.close()


def low_attendance_alert_job():
    db = SessionLocal()

    try:
        result = generate_low_attendance_alerts(db)
        print("Low attendance alert result:", result)

    except Exception as error:
        db.rollback()
        print("Low attendance alert error:", error)

    finally:
        db.close()


def email_delivery_job():
    db = SessionLocal()

    try:
        result = process_pending_emails(db)
        print("Email delivery result:", result)

    except Exception as error:
        db.rollback()
        print("Email delivery error:", error)

    finally:
        db.close()


def start_scheduler():
    if scheduler.running:
        return

    # Phase 6 + Phase 10: every minute.
    scheduler.add_job(
        attendance_scheduler_job,
        trigger="interval",
        minutes=1,
        id="faceattend_timetable_scheduler",
        replace_existing=True,
        max_instances=1,
        coalesce=True
    )

    # Check for attendance threshold crossings daily.
    scheduler.add_job(
        low_attendance_alert_job,
        trigger="cron",
        hour=8,
        minute=0,
        id="faceattend_low_attendance_alerts",
        replace_existing=True,
        max_instances=1,
        coalesce=True
    )

    # Retry pending and failed emails every 10 minutes.
    scheduler.add_job(
        email_delivery_job,
        trigger="interval",
        minutes=10,
        id="faceattend_email_delivery",
        replace_existing=True,
        max_instances=1,
        coalesce=True
    )

    scheduler.start()


def stop_scheduler():
    if scheduler.running:
        scheduler.shutdown()