
from datetime import date, datetime, time
from zoneinfo import ZoneInfo

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from sqlalchemy.exc import IntegrityError

from app.dependencies.database import get_db
from app.dependencies.auth import require_role

from app.models.attendance import (
    ClassTimetable,
    ClassScheduleException,
    AttendanceSession,
)

from app.models.academics import CourseOffering

from app.schemas.timetable import (
    TimetableCreate,
    TimetableUpdate,
    TimetableResponse,
    ScheduleExceptionCreate,
    ScheduleExceptionResponse,
    AttendanceSessionResponse,
)

from app.services.timetable_scheduler import (
    create_sessions_for_date,
    update_session_statuses,
)


router = APIRouter(
    prefix="/api/admin/timetable",
    tags=["Timetable Management"]
)

TIMEZONE = ZoneInfo("Asia/Karachi")


# ---------------------------------------------------------
# COMMON VALIDATION FUNCTIONS
# ---------------------------------------------------------

def pakistan_today() -> date:
    return datetime.now(TIMEZONE).date()


def validate_lecture_duration(start: time, end: time):
    start_minutes = start.hour * 60 + start.minute
    end_minutes = end.hour * 60 + end.minute

    if start.second != 0 or end.second != 0:
        raise HTTPException(
            status_code=400,
            detail="Lecture times must use whole minutes."
        )

    if end_minutes - start_minutes != 60:
        raise HTTPException(
            status_code=400,
            detail="Every lecture must be exactly 60 minutes."
        )


def times_overlap(
    first_start: time,
    first_end: time,
    second_start: time,
    second_end: time
) -> bool:
    """
    Uses half-open intervals.

    09:00–10:00 and 10:00–11:00 do not overlap.
    09:00–10:00 and 09:30–10:30 do overlap.
    """
    return (
        first_start < second_end
        and second_start < first_end
    )


def date_ranges_overlap(
    first_start: date,
    first_end: date | None,
    second_start: date,
    second_end: date | None
) -> bool:
    first_last = first_end or date.max
    second_last = second_end or date.max

    return (
        first_start <= second_last
        and second_start <= first_last
    )


def get_offering(db: Session, offering_id: int):
    offering = (
        db.query(CourseOffering)
        .filter(CourseOffering.id == offering_id)
        .first()
    )

    if not offering:
        raise HTTPException(
            status_code=404,
            detail="Course offering not found."
        )

    return offering


def get_timetable_conflict(
    db: Session,
    course_offering_id: int,
    day_of_week: int,
    start_time: time,
    end_time: time,
    room_number: str | None,
    effective_from: date,
    effective_until: date | None,
    exclude_timetable_id: int | None = None
):
    """
    Checks recurring timetable conflicts.

    A conflict occurs when:
    - The day is the same.
    - The effective date ranges overlap.
    - The lecture times overlap.
    - At least one resource is shared:
      room, teacher, or section.
    """

    new_offering = get_offering(db, course_offering_id)

    query = (
        db.query(ClassTimetable, CourseOffering)
        .join(
            CourseOffering,
            ClassTimetable.course_offering_id == CourseOffering.id
        )
        .filter(
            ClassTimetable.is_active.is_(True),
            ClassTimetable.day_of_week == day_of_week
        )
    )

    if exclude_timetable_id is not None:
        query = query.filter(
            ClassTimetable.id != exclude_timetable_id
        )

    existing_rows = query.all()

    normalized_room = (
        room_number.strip().casefold()
        if room_number and room_number.strip()
        else None
    )

    for existing, existing_offering in existing_rows:

        if not date_ranges_overlap(
            effective_from,
            effective_until,
            existing.effective_from,
            existing.effective_until
        ):
            continue

        if not times_overlap(
            start_time,
            end_time,
            existing.start_time,
            existing.end_time
        ):
            continue

        same_room = False

        if normalized_room and existing.room_number:
            same_room = (
                normalized_room
                == existing.room_number.strip().casefold()
            )

        same_teacher = (
            new_offering.teacher_id
            == existing_offering.teacher_id
        )

        same_section = (
            new_offering.section_id
            == existing_offering.section_id
        )

        if same_room:
            return (
                f"Room {room_number} is already booked "
                "during this time."
            )

        if same_teacher:
            return (
                "This teacher already has another lecture "
                "during this time."
            )

        if same_section:
            return (
                "This section already has another lecture "
                "during this time."
            )

    return None


def get_exception_conflict(
    db: Session,
    timetable: ClassTimetable,
    target_date: date,
    new_start: time,
    new_end: time
):
    """
    Checks a rescheduled lecture against all other
    active timetables scheduled on that exact date.
    """

    current_offering = get_offering(
        db,
        timetable.course_offering_id
    )

    rows = (
        db.query(ClassTimetable, CourseOffering)
        .join(
            CourseOffering,
            ClassTimetable.course_offering_id == CourseOffering.id
        )
        .filter(
            ClassTimetable.id != timetable.id,
            ClassTimetable.is_active.is_(True),
            ClassTimetable.day_of_week == target_date.weekday() + 1,
            ClassTimetable.effective_from <= target_date
        )
        .all()
    )

    current_room = (
        timetable.room_number.strip().casefold()
        if timetable.room_number and timetable.room_number.strip()
        else None
    )

    for other_timetable, other_offering in rows:

        if (
            other_timetable.effective_until is not None
            and target_date > other_timetable.effective_until
        ):
            continue

        other_exception = (
            db.query(ClassScheduleException)
            .filter(
                ClassScheduleException.timetable_id == other_timetable.id,
                ClassScheduleException.exception_date == target_date
            )
            .first()
        )

        if other_exception and other_exception.exception_type == "cancelled":
            continue

        if other_exception and other_exception.exception_type == "rescheduled":
            other_start = other_exception.new_start_time
            other_end = other_exception.new_end_time
        else:
            other_start = other_timetable.start_time
            other_end = other_timetable.end_time

        if not times_overlap(
            new_start,
            new_end,
            other_start,
            other_end
        ):
            continue

        other_room = (
            other_timetable.room_number.strip().casefold()
            if other_timetable.room_number
            and other_timetable.room_number.strip()
            else None
        )

        same_room = (
            current_room is not None
            and current_room == other_room
        )

        same_teacher = (
            current_offering.teacher_id
            == other_offering.teacher_id
        )

        same_section = (
            current_offering.section_id
            == other_offering.section_id
        )

        if same_room:
            return (
                f"Room {timetable.room_number} is already booked "
                "during the replacement time."
            )

        if same_teacher:
            return (
                "The teacher already has another lecture "
                "during the replacement time."
            )

        if same_section:
            return (
                "The section already has another lecture "
                "during the replacement time."
            )

    return None


# ---------------------------------------------------------
# GET ALL TIMETABLES
# ---------------------------------------------------------

@router.get("/", response_model=list[TimetableResponse])
def get_timetables(
    db: Session = Depends(get_db),
    admin=Depends(require_role("admin"))
):
    return (
        db.query(ClassTimetable)
        .order_by(
            ClassTimetable.day_of_week,
            ClassTimetable.start_time
        )
        .all()
    )


# ---------------------------------------------------------
# CREATE TIMETABLE
# ---------------------------------------------------------

@router.post("/", response_model=TimetableResponse)
def create_timetable(
    data: TimetableCreate,
    db: Session = Depends(get_db),
    admin=Depends(require_role("admin"))
):
    today = pakistan_today()

    if data.effective_start_date < today:
        raise HTTPException(
            status_code=400,
            detail="Timetable start date cannot be in the past."
        )

    if (
        data.effective_end_date is not None
        and data.effective_end_date < data.effective_start_date
    ):
        raise HTTPException(
            status_code=400,
            detail="End date cannot be before start date."
        )

    validate_lecture_duration(
        data.start_time,
        data.end_time
    )

    get_offering(db, data.course_offering_id)

    conflict = get_timetable_conflict(
        db=db,
        course_offering_id=data.course_offering_id,
        day_of_week=data.day_of_week,
        start_time=data.start_time,
        end_time=data.end_time,
        room_number=data.room_number,
        effective_from=data.effective_start_date,
        effective_until=data.effective_end_date
    )

    if conflict:
        raise HTTPException(
            status_code=409,
            detail=conflict
        )

    timetable = ClassTimetable(
        course_offering_id=data.course_offering_id,
        day_of_week=data.day_of_week,
        start_time=data.start_time,
        end_time=data.end_time,
        grace_period_minutes=data.grace_period_minutes,
        room_number=data.room_number,
        effective_from=data.effective_start_date,
        effective_until=data.effective_end_date
    )

    try:
        db.add(timetable)
        db.commit()
        db.refresh(timetable)

    except IntegrityError:
        db.rollback()
        raise HTTPException(
            status_code=409,
            detail="Timetable conflicts with an existing database constraint."
        )

    return timetable


# ---------------------------------------------------------
# UPDATE TIMETABLE
# ---------------------------------------------------------

@router.put("/{timetable_id}", response_model=TimetableResponse)
def update_timetable(
    timetable_id: int,
    data: TimetableUpdate,
    db: Session = Depends(get_db),
    admin=Depends(require_role("admin"))
):
    timetable = (
        db.query(ClassTimetable)
        .filter(ClassTimetable.id == timetable_id)
        .first()
    )

    if not timetable:
        raise HTTPException(
            status_code=404,
            detail="Timetable not found."
        )

    update_data = data.model_dump(exclude_unset=True)

    # Convert API field names into actual ORM field names.
    field_mapping = {
        "effective_start_date": "effective_from",
        "effective_end_date": "effective_until"
    }

    values = {
        "course_offering_id": timetable.course_offering_id,
        "day_of_week": timetable.day_of_week,
        "start_time": timetable.start_time,
        "end_time": timetable.end_time,
        "grace_period_minutes": timetable.grace_period_minutes,
        "room_number": timetable.room_number,
        "effective_from": timetable.effective_from,
        "effective_until": timetable.effective_until,
        "is_active": timetable.is_active
    }

    for key, value in update_data.items():
        actual_key = field_mapping.get(key, key)
        values[actual_key] = value

    today = pakistan_today()

    if (
        "effective_start_date" in update_data
        and values["effective_from"] < today
    ):
        raise HTTPException(
            status_code=400,
            detail="A new timetable start date cannot be in the past."
        )

    if (
        values["effective_until"] is not None
        and values["effective_until"] < values["effective_from"]
    ):
        raise HTTPException(
            status_code=400,
            detail="End date cannot be before start date."
        )

    validate_lecture_duration(
        values["start_time"],
        values["end_time"]
    )

    get_offering(db, values["course_offering_id"])

    if values["room_number"] is not None:
        values["room_number"] = values["room_number"].strip() or None

    if values["is_active"]:
        conflict = get_timetable_conflict(
            db=db,
            course_offering_id=values["course_offering_id"],
            day_of_week=values["day_of_week"],
            start_time=values["start_time"],
            end_time=values["end_time"],
            room_number=values["room_number"],
            effective_from=values["effective_from"],
            effective_until=values["effective_until"],
            exclude_timetable_id=timetable.id
        )

        if conflict:
            raise HTTPException(
                status_code=409,
                detail=conflict
            )

    for key, value in values.items():
        setattr(timetable, key, value)

    try:
        db.commit()
        db.refresh(timetable)

    except IntegrityError:
        db.rollback()
        raise HTTPException(
            status_code=409,
            detail="Timetable conflicts with an existing database constraint."
        )

    return timetable


# ---------------------------------------------------------
# DEACTIVATE TIMETABLE
# ---------------------------------------------------------

@router.delete("/{timetable_id}")
def delete_timetable(
    timetable_id: int,
    db: Session = Depends(get_db),
    admin=Depends(require_role("admin"))
):
    timetable = (
        db.query(ClassTimetable)
        .filter(ClassTimetable.id == timetable_id)
        .first()
    )

    if not timetable:
        raise HTTPException(
            status_code=404,
            detail="Timetable not found."
        )

    timetable.is_active = False

    db.commit()

    return {
        "success": True,
        "message": "Timetable deactivated."
    }


# ---------------------------------------------------------
# CREATE SCHEDULE EXCEPTION
# ---------------------------------------------------------

@router.post(
    "/exceptions",
    response_model=ScheduleExceptionResponse
)
def create_schedule_exception(
    data: ScheduleExceptionCreate,
    db: Session = Depends(get_db),
    admin=Depends(require_role("admin"))
):
    today = pakistan_today()

    if data.exception_date < today:
        raise HTTPException(
            status_code=400,
            detail="You cannot create an exception for a past date."
        )

    timetable = (
        db.query(ClassTimetable)
        .filter(ClassTimetable.id == data.timetable_id)
        .first()
    )

    if not timetable:
        raise HTTPException(
            status_code=404,
            detail="Timetable not found."
        )

    if not timetable.is_active:
        raise HTTPException(
            status_code=400,
            detail="Cannot add an exception to an inactive timetable."
        )

    if data.exception_date.weekday() + 1 != timetable.day_of_week:
        raise HTTPException(
            status_code=400,
            detail="The selected date is not a scheduled day for this timetable."
        )

    if data.exception_date < timetable.effective_from:
        raise HTTPException(
            status_code=400,
            detail="Exception date is before the timetable start date."
        )

    if (
        timetable.effective_until is not None
        and data.exception_date > timetable.effective_until
    ):
        raise HTTPException(
            status_code=400,
            detail="Exception date is after the timetable end date."
        )

    existing = (
        db.query(ClassScheduleException)
        .filter(
            ClassScheduleException.timetable_id == data.timetable_id,
            ClassScheduleException.exception_date == data.exception_date
        )
        .first()
    )

    if existing:
        raise HTTPException(
            status_code=409,
            detail="An exception already exists for this lecture date."
        )

    session = (
        db.query(AttendanceSession)
        .filter(
            AttendanceSession.timetable_id == timetable.id,
            AttendanceSession.session_date == data.exception_date
        )
        .first()
    )

    if session and session.status in ["active", "completed"]:
        raise HTTPException(
            status_code=400,
            detail="An active or completed lecture cannot be rescheduled or cancelled."
        )

    if data.exception_type == "rescheduled":

        validate_lecture_duration(
            data.replacement_start_time,
            data.replacement_end_time
        )

        conflict = get_exception_conflict(
            db=db,
            timetable=timetable,
            target_date=data.exception_date,
            new_start=data.replacement_start_time,
            new_end=data.replacement_end_time
        )

        if conflict:
            raise HTTPException(
                status_code=409,
                detail=conflict
            )

    exception = ClassScheduleException(
        timetable_id=data.timetable_id,
        exception_date=data.exception_date,
        exception_type=data.exception_type,
        new_start_time=data.replacement_start_time,
        new_end_time=data.replacement_end_time,
        reason=data.reason
    )

    try:
        db.add(exception)
        db.flush()

        # If the scheduler already created a future session,
        # keep that session synchronized with the exception.
        if session:
            if data.exception_type == "cancelled":
                session.status = "cancelled"

            else:
                session.start_time = datetime.combine(
                    data.exception_date,
                    data.replacement_start_time
                )

                session.end_time = datetime.combine(
                    data.exception_date,
                    data.replacement_end_time
                )

        db.commit()
        db.refresh(exception)

    except IntegrityError:
        db.rollback()
        raise HTTPException(
            status_code=409,
            detail="An exception already exists for this date."
        )

    return exception


# ---------------------------------------------------------
# GET SCHEDULE EXCEPTIONS
# ---------------------------------------------------------

@router.get(
    "/exceptions",
    response_model=list[ScheduleExceptionResponse]
)
def get_schedule_exceptions(
    db: Session = Depends(get_db),
    admin=Depends(require_role("admin"))
):
    return (
        db.query(ClassScheduleException)
        .order_by(ClassScheduleException.exception_date)
        .all()
    )


# ---------------------------------------------------------
# DELETE SCHEDULE EXCEPTION
# ---------------------------------------------------------

@router.delete("/exceptions/{exception_id}")
def delete_schedule_exception(
    exception_id: int,
    db: Session = Depends(get_db),
    admin=Depends(require_role("admin"))
):
    exception = (
        db.query(ClassScheduleException)
        .filter(ClassScheduleException.id == exception_id)
        .first()
    )

    if not exception:
        raise HTTPException(
            status_code=404,
            detail="Schedule exception not found."
        )

    session = (
        db.query(AttendanceSession)
        .filter(
            AttendanceSession.timetable_id == exception.timetable_id,
            AttendanceSession.session_date == exception.exception_date
        )
        .first()
    )

    if session and session.status in ["active", "completed"]:
        raise HTTPException(
            status_code=400,
            detail="Cannot remove an exception from an active or completed lecture."
        )

    db.delete(exception)

    # If a future session exists, restore the original timetable times.
    if session:
        timetable = (
            db.query(ClassTimetable)
            .filter(ClassTimetable.id == exception.timetable_id)
            .first()
        )

        if timetable:
            session.start_time = datetime.combine(
                exception.exception_date,
                timetable.start_time
            )

            session.end_time = datetime.combine(
                exception.exception_date,
                timetable.end_time
            )

            session.status = "scheduled"

    db.commit()

    return {
        "success": True,
        "message": "Schedule exception deleted."
    }


# ---------------------------------------------------------
# MANUALLY GENERATE SESSIONS FOR A DATE
# ---------------------------------------------------------

@router.post("/generate/{target_date}")
def generate_sessions(
    target_date: date,
    db: Session = Depends(get_db),
    admin=Depends(require_role("admin"))
):
    count = create_sessions_for_date(db, target_date)

    update_session_statuses(db, target_date)

    return {
        "success": True,
        "date": target_date,
        "created_sessions": count
    }


# ---------------------------------------------------------
# GET ATTENDANCE SESSIONS
# ---------------------------------------------------------

@router.get(
    "/sessions",
    response_model=list[AttendanceSessionResponse]
)
def get_sessions(
    target_date: date | None = None,
    db: Session = Depends(get_db),
    admin=Depends(require_role("admin"))
):
    query = db.query(AttendanceSession)

    if target_date:
        query = query.filter(
            AttendanceSession.session_date == target_date
        )

    return (
        query.order_by(
            AttendanceSession.session_date,
            AttendanceSession.start_time
        )
        .all()
    )
