
from datetime import date, time
from typing import Literal
from zoneinfo import ZoneInfo

from pydantic import BaseModel, Field, model_validator


PAKISTAN_TIMEZONE = ZoneInfo("Asia/Karachi")


def get_pakistan_today() -> date:
    from datetime import datetime
    return datetime.now(PAKISTAN_TIMEZONE).date()


def validate_lecture_times(start: time, end: time, message: str):
    if start.second != 0 or start.microsecond != 0:
        raise ValueError("Lecture times must use whole minutes.")

    if end.second != 0 or end.microsecond != 0:
        raise ValueError("Lecture times must use whole minutes.")

    start_minutes = start.hour * 60 + start.minute
    end_minutes = end.hour * 60 + end.minute

    if end_minutes - start_minutes != 60:
        raise ValueError(message)


class TimetableCreate(BaseModel):
    course_offering_id: int = Field(gt=0)
    day_of_week: int = Field(ge=1, le=7)
    start_time: time
    end_time: time
    grace_period_minutes: int = Field(default=15, ge=0, le=60)
    room_number: str | None = Field(default=None, max_length=50)
    effective_start_date: date
    effective_end_date: date | None = None

    @model_validator(mode="after")
    def validate_timetable(self):
        validate_lecture_times(
            self.start_time,
            self.end_time,
            "Every lecture must be exactly 60 minutes."
        )

        today = get_pakistan_today()

        if self.effective_start_date < today:
            raise ValueError(
                "Timetable start date cannot be in the past."
            )

        if self.effective_end_date:
            if self.effective_end_date < self.effective_start_date:
                raise ValueError(
                    "Effective end date cannot be before start date."
                )

        if self.room_number is not None:
            self.room_number = self.room_number.strip() or None

        return self


class TimetableUpdate(BaseModel):
    course_offering_id: int | None = Field(default=None, gt=0)
    day_of_week: int | None = Field(default=None, ge=1, le=7)
    start_time: time | None = None
    end_time: time | None = None
    grace_period_minutes: int | None = Field(default=None, ge=0, le=60)
    room_number: str | None = Field(default=None, max_length=50)
    effective_start_date: date | None = None
    effective_end_date: date | None = None
    is_active: bool | None = None


class TimetableResponse(BaseModel):
    id: int
    course_offering_id: int
    day_of_week: int
    start_time: time
    end_time: time
    grace_period_minutes: int
    room_number: str | None

    # Database field: effective_from
    effective_start_date: date = Field(
        validation_alias="effective_from"
    )

    # Database field: effective_until
    effective_end_date: date | None = Field(
        validation_alias="effective_until"
    )

    is_active: bool

    model_config = {"from_attributes": True}


class ScheduleExceptionCreate(BaseModel):
    timetable_id: int = Field(gt=0)
    exception_date: date
    exception_type: Literal["cancelled", "rescheduled"]
    replacement_start_time: time | None = None
    replacement_end_time: time | None = None
    reason: str = Field(min_length=3, max_length=500)

    @model_validator(mode="after")
    def validate_exception(self):
        if self.exception_date < get_pakistan_today():
            raise ValueError(
                "You cannot create an exception for a past date."
            )

        if self.exception_type == "cancelled":
            if (
                self.replacement_start_time is not None
                or self.replacement_end_time is not None
            ):
                raise ValueError(
                    "Cancelled lectures must not have replacement times."
                )

        if self.exception_type == "rescheduled":
            if (
                self.replacement_start_time is None
                or self.replacement_end_time is None
            ):
                raise ValueError(
                    "Rescheduled lecture requires replacement times."
                )

            validate_lecture_times(
                self.replacement_start_time,
                self.replacement_end_time,
                "Rescheduled lecture must also be exactly 60 minutes."
            )

        return self


class ScheduleExceptionResponse(BaseModel):
    id: int
    timetable_id: int
    exception_date: date
    exception_type: str

    # Database fields: new_start_time and new_end_time
    replacement_start_time: time | None = Field(
        validation_alias="new_start_time"
    )
    replacement_end_time: time | None = Field(
        validation_alias="new_end_time"
    )

    reason: str

    model_config = {"from_attributes": True}


class AttendanceSessionResponse(BaseModel):
    id: int
    course_offering_id: int
    session_date: date
    status: str
    timetable_id: int
    grace_period_minutes: int
    creation_source: str

    model_config = {"from_attributes": True}
