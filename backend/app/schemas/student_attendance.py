from datetime import datetime
from pydantic import BaseModel


class AttendanceSessionOption(BaseModel):
    session_id: int
    course_offering_id: int
    course_code: str
    course_name: str
    session_date: str
    start_time: datetime
    end_time: datetime
    status: str
    grace_period_minutes: int


class MarkAttendanceRequest(BaseModel):
    verification_attempt_id: int


class MarkAttendanceResponse(BaseModel):
    success: bool
    message: str
    attendance_id: int
    student_id: int
    session_id: int
    status: str
    attendance_method: str
    marked_at: datetime


class AttendanceRecordResponse(BaseModel):
    attendance_id: int
    session_id: int
    course_offering_id: int
    course_code: str
    course_name: str
    session_date: str
    status: str
    attendance_method: str
    marked_at: datetime
    remarks: str | None


class AttendanceSummaryResponse(BaseModel):
    course_offering_id: int
    course_code: str
    course_name: str
    total_sessions: int
    present_count: int
    late_count: int
    absent_count: int
    excused_count: int
    attendance_percentage: float
    attendance_threshold: float
    is_defaulter: bool