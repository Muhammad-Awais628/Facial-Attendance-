from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from sqlalchemy import func
from app.dependencies.database import get_db
from app.dependencies.auth import get_current_user

from app.models.users import User, Student
from app.models.academics import (
    Enrollment,
    CourseOffering,
    Course
)
from app.models.attendance import (
    AttendanceSession,
    AttendanceRecord
)

from app.schemas.student_attendance import (
    AttendanceSessionOption,
    MarkAttendanceRequest,
    MarkAttendanceResponse,
    AttendanceRecordResponse,
    AttendanceSummaryResponse
)

from app.services.student_attendance_service import (
    get_active_student,
    mark_student_attendance
)


router = APIRouter(
    prefix="/api/student/attendance",
    tags=["Student Attendance"]
)


# GET ACTIVE ATTENDANCE SESSIONS

@router.get(
    "/sessions",
    response_model=list[AttendanceSessionOption]
)
def get_student_active_sessions(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    student = get_active_student(
        db,
        current_user
    )

    sessions = db.query(
        AttendanceSession,
        CourseOffering,
        Course
    ).join(
        Enrollment,
        Enrollment.course_offering_id
        == AttendanceSession.course_offering_id
    ).join(
        CourseOffering,
        CourseOffering.id
        == AttendanceSession.course_offering_id
    ).join(
        Course,
        Course.id == CourseOffering.course_id
    ).filter(
        Enrollment.student_id == student.id,
        Enrollment.status == "active",
        AttendanceSession.status == "active"
    ).order_by(
        AttendanceSession.start_time
    ).all()

    result = []

    for session, offering, course in sessions:
        result.append(
            AttendanceSessionOption(
                session_id=session.id,
                course_offering_id=offering.id,
                course_code=course.course_code,
                course_name=course.course_name,
                session_date=session.session_date.isoformat(),
                start_time=session.start_time,
                end_time=session.end_time,
                status=session.status,
                grace_period_minutes=session.grace_period_minutes
            )
        )

    return result


# MARK ATTENDANCE USING A SUCCESSFUL FACE ATTEMPT

@router.post(
    "/mark/{session_id}",
    response_model=MarkAttendanceResponse
)
def mark_attendance(
    session_id: int,
    data: MarkAttendanceRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    record = mark_student_attendance(
        db=db,
        current_user=current_user,
        session_id=session_id,
        verification_attempt_id=data.verification_attempt_id
    )

    return MarkAttendanceResponse(
        success=True,
        message="Attendance marked successfully.",
        attendance_id=record.id,
        student_id=record.student_id,
        session_id=record.attendance_session_id,
        status=record.status,
        attendance_method=record.attendance_method,
        marked_at=record.marked_at
    )


# GET STUDENT ATTENDANCE RECORDS

@router.get(
    "/records",
    response_model=list[AttendanceRecordResponse]
)
def get_student_attendance_records(
    course_offering_id: int | None = None,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    student = get_active_student(
        db,
        current_user
    )

    query = db.query(
        AttendanceRecord,
        AttendanceSession,
        CourseOffering,
        Course
    ).join(
        AttendanceSession,
        AttendanceSession.id
        == AttendanceRecord.attendance_session_id
    ).join(
        CourseOffering,
        CourseOffering.id
        == AttendanceSession.course_offering_id
    ).join(
        Course,
        Course.id == CourseOffering.course_id
    ).filter(
        AttendanceRecord.student_id == student.id
    )

    if course_offering_id is not None:
        query = query.filter(
            AttendanceSession.course_offering_id
            == course_offering_id
        )

    rows = query.order_by(
        AttendanceSession.session_date.desc(),
        AttendanceRecord.marked_at.desc()
    ).all()

    result = []

    for record, session, offering, course in rows:
        result.append(
            AttendanceRecordResponse(
                attendance_id=record.id,
                session_id=session.id,
                course_offering_id=offering.id,
                course_code=course.course_code,
                course_name=course.course_name,
                session_date=session.session_date.isoformat(),
                status=record.status,
                attendance_method=record.attendance_method,
                marked_at=record.marked_at,
                remarks=record.remarks
            )
        )

    return result


# GET COURSE-WISE ATTENDANCE SUMMARY

@router.get(
    "/summary",
    response_model=list[AttendanceSummaryResponse]
)
def get_student_attendance_summary(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    student = get_active_student(
        db,
        current_user
    )

    enrollments = db.query(
        Enrollment,
        CourseOffering,
        Course
    ).join(
        CourseOffering,
        CourseOffering.id
        == Enrollment.course_offering_id
    ).join(
        Course,
        Course.id == CourseOffering.course_id
    ).filter(
        Enrollment.student_id == student.id,
        Enrollment.status == "active"
    ).all()

    result = []

    for enrollment, offering, course in enrollments:

        # Only completed lectures count as held classes.
        total_sessions = db.query(
            func.count(AttendanceSession.id)
        ).filter(
            AttendanceSession.course_offering_id == offering.id,
            AttendanceSession.status == "completed",
            AttendanceSession.session_date >= enrollment.enrollment_date
        ).scalar() or 0

        records = db.query(
            AttendanceRecord.status,
            func.count(AttendanceRecord.id)
        ).join(
            AttendanceSession,
            AttendanceSession.id
            == AttendanceRecord.attendance_session_id
        ).filter(
            AttendanceRecord.student_id == student.id,
            AttendanceSession.course_offering_id == offering.id,
            AttendanceSession.status == "completed",
            AttendanceSession.session_date >= enrollment.enrollment_date
        ).group_by(
            AttendanceRecord.status
        ).all()

        status_counts = {
            "present": 0,
            "late": 0,
            "absent": 0,
            "excused": 0
        }

        for status_name, count in records:
            if status_name in status_counts:
                status_counts[status_name] = count

        present_count = status_counts["present"]
        late_count = status_counts["late"]
        excused_count = status_counts["excused"]

        # An excused class is excluded from the attendance denominator.
        eligible_sessions = max(
            total_sessions - excused_count,
            0
        )

        attended_count = present_count + late_count

        if eligible_sessions > 0:
            percentage = (
                attended_count / eligible_sessions
            ) * 100
        else:
            percentage = 0.0

        absent_count = max(
            eligible_sessions - attended_count,
            0
        )

        threshold = float(
            offering.attendance_threshold
        )

        result.append(
            AttendanceSummaryResponse(
                course_offering_id=offering.id,
                course_code=course.course_code,
                course_name=course.course_name,
                total_sessions=total_sessions,
                present_count=present_count,
                late_count=late_count,
                absent_count=absent_count,
                excused_count=excused_count,
                attendance_percentage=round(
                    percentage,
                    2
                ),
                attendance_threshold=threshold,
                is_defaulter=(
                    eligible_sessions > 0
                    and percentage < threshold
                )
            )
        )

    return result