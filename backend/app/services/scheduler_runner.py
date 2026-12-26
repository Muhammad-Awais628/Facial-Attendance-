from zoneinfo import ZoneInfo

from apscheduler.schedulers.background import BackgroundScheduler

from app.database import SessionLocal

from app.services.timetable_scheduler import run_scheduler_for_today

from app.services.automatic_absence_service import (
    run_automatic_absence_for_today
)


TIMEZONE = ZoneInfo("Asia/Karachi")

scheduler = BackgroundScheduler(
    timezone=TIMEZONE
)


def scheduler_job():
    db = SessionLocal()

    try:
        # Create today's timetable sessions and update their statuses.
        run_scheduler_for_today(db)

        # Mark absent after sessions are completed.
        run_automatic_absence_for_today(db)

    except Exception as error:
        print("FaceAttend attendance scheduler error:", error)

    finally:
        db.close()


def start_scheduler():
    if not scheduler.running:
        scheduler.add_job(
            scheduler_job,
            trigger="interval",
            minutes=1,
            id="faceattend_timetable_scheduler",
            replace_existing=True,
            max_instances=1,
            coalesce=True
        )

        scheduler.start()


def stop_scheduler():
    if scheduler.running:
        scheduler.shutdown()