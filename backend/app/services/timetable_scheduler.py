
from datetime import date, datetime, time
from zoneinfo import ZoneInfo

from sqlalchemy.orm import Session
from sqlalchemy.exc import IntegrityError

from app.models.attendance import (
    ClassTimetable,
    ClassScheduleException,
    AttendanceSession,
)


TIMEZONE = ZoneInfo("Asia/Karachi")


def get_pakistan_now() -> datetime:
    # Store local Pakistan time as a naive datetime because the
    # existing ORM DateTime columns may not be timezone-aware.
    return datetime.now(TIMEZONE).replace(tzinfo=None)


def get_pakistan_today() -> date:
    return datetime.now(TIMEZONE).date()


def get_weekday_number(target_date: date) -> int:
    # Monday = 1, Sunday = 7
    return target_date.weekday() + 1


def combine_date_time(target_date: date, target_time: time) -> datetime:
    return datetime.combine(target_date, target_time)


def get_lecture_times(
    timetable: ClassTimetable,
    exception: ClassScheduleException | None
):
    if exception and exception.exception_type == "cancelled":
        return None, None

    if exception and exception.exception_type == "rescheduled":
        return exception.new_start_time, exception.new_end_time

    return timetable.start_time, timetable.end_time


def create_sessions_for_date(db: Session, target_date: date) -> int:
    weekday = get_weekday_number(target_date)

    timetables = (
        db.query(ClassTimetable)
        .filter(
            ClassTimetable.day_of_week == weekday,
            ClassTimetable.is_active.is_(True),
            ClassTimetable.effective_from <= target_date
        )
        .all()
    )

    created_count = 0

    try:
        for timetable in timetables:

            if (
                timetable.effective_until is not None
                and target_date > timetable.effective_until
            ):
                continue

            exception = (
                db.query(ClassScheduleException)
                .filter(
                    ClassScheduleException.timetable_id == timetable.id,
                    ClassScheduleException.exception_date == target_date
                )
                .first()
            )

            start_time, end_time = get_lecture_times(
                timetable,
                exception
            )

            # Cancelled lecture: do not create a session.
            if start_time is None or end_time is None:
                continue

            start_minutes = start_time.hour * 60 + start_time.minute
            end_minutes = end_time.hour * 60 + end_time.minute

            # Safety check: every lecture must be 60 minutes.
            if end_minutes - start_minutes != 60:
                continue

            existing_session = (
                db.query(AttendanceSession)
                .filter(
                    AttendanceSession.timetable_id == timetable.id,
                    AttendanceSession.session_date == target_date
                )
                .first()
            )

            if existing_session:
                continue

            lecture_start = combine_date_time(
                target_date,
                start_time
            )

            lecture_end = combine_date_time(
                target_date,
                end_time
            )

            session = AttendanceSession(
                timetable_id=timetable.id,
                course_offering_id=timetable.course_offering_id,
                session_date=target_date,
                start_time=lecture_start,
                end_time=lecture_end,
                grace_period_minutes=timetable.grace_period_minutes,
                creation_source="system",
                created_by=None,
                status="scheduled"
            )

            db.add(session)
            created_count += 1

        db.commit()

    except IntegrityError:
        # The unique timetable_id + session_date constraint protects
        # against duplicate sessions if two scheduler runs overlap.
        db.rollback()

        # A duplicate race should not create duplicate sessions.
        # A later scheduler run can process any other missing sessions.
        return 0

    except Exception:
        db.rollback()
        raise

    return created_count


def update_session_statuses(
    db: Session,
    target_date: date
) -> None:
    now = get_pakistan_now()

    sessions = (
        db.query(AttendanceSession)
        .filter(
            AttendanceSession.session_date <= target_date,
            AttendanceSession.status.in_(["scheduled", "active"])
        )
        .all()
    )

    for session in sessions:

        # Do not change sessions explicitly cancelled by an admin.
        if session.status == "cancelled":
            continue

        if session.start_time is None or session.end_time is None:
            continue

        session_start = session.start_time
        session_end = session.end_time

        # Handle timezone-aware values if the database driver returns them.
        if session_start.tzinfo is not None:
            session_start = session_start.replace(tzinfo=None)

        if session_end.tzinfo is not None:
            session_end = session_end.replace(tzinfo=None)

        if now < session_start:
            session.status = "scheduled"

        elif session_start <= now < session_end:
            session.status = "active"

        else:
            session.status = "completed"

    db.commit()


def run_scheduler_for_today(db: Session) -> int:
    today = get_pakistan_today()

    created = create_sessions_for_date(db, today)

    update_session_statuses(db, today)

    return created
