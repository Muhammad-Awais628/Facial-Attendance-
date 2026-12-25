from datetime import datetime
from zoneinfo import ZoneInfo

from apscheduler.schedulers.background import BackgroundScheduler

from app.database import SessionLocal

from app.services.timetable_scheduler import (
    run_scheduler_for_today
)

TIMEZONE = ZoneInfo("Asia/Karachi")

scheduler = BackgroundScheduler(
    timezone=TIMEZONE
)


def scheduler_job():
    db = SessionLocal()

    try:
        run_scheduler_for_today(db)

    except Exception as error:
        print("Timetable scheduler error:", error)

    finally:
        db.close()


def start_scheduler():
    if not scheduler.running:
        scheduler.add_job(
            scheduler_job,
            trigger="interval",
            minutes=1,
            id="faceattend_timetable_scheduler",
            replace_existing=True
        )

        scheduler.start()


def stop_scheduler():
    if scheduler.running:
        scheduler.shutdown()