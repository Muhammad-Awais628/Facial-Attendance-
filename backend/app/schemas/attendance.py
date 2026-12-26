from datetime import date, datetime

from pydantic import BaseModel, Field


class TeacherSessionResponse(BaseModel):
    session_id: int
    course_offering_id: int
    course_code: str
    course_name: str
    section_name: str
    session_date: date
    start_time: datetime
    end_time: datetime | None
    status: str
    grace_period_minutes: int


class TeacherRosterStudent(BaseModel):
    student_id: int
    registration_number: str
    full_name: str
    email: str
    attendance_id: int | None
    attendance_status: str | None
    attendance_method: str | None


class ManualAttendanceRequest(BaseModel):
    status: str
    reason_code: str = Field(min_length=3, max_length=50)
    explanation: str = Field(min_length=10, max_length=1000)


class ManualAttendanceResponse(BaseModel):
    success: bool
    message: str
    attendance_id: int
    student_id: int
    session_id: int
    status: str
    review_status: str


class AdminManualReviewItem(BaseModel):
    log_id: int
    attendance_id: int
    student_id: int
    registration_number: str
    student_name: str
    teacher_id: int
    teacher_name: str
    session_id: int
    course_code: str
    course_name: str
    attendance_status: str
    reason_code: str
    explanation: str
    review_status: str
    created_at: datetime | None


class AdminReviewRequest(BaseModel):
    decision: str
    review_note: str = Field(min_length=3, max_length=1000)


class AdminReviewResponse(BaseModel):
    success: bool
    message: str
    log_id: int
    review_status: str