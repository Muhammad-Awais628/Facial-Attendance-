from datetime import datetime

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.dependencies.database import get_db
from app.dependencies.auth import get_current_user, require_role

from app.models.users import User, Teacher, Student
from app.models.academics import Enrollment, CourseOffering, Course, ClassSection
from app.models.attendance import AttendanceSession, AttendanceRecord, ManualAttendanceLog
from app.models.system import AuditLog

from app.schemas.attendance import (
    TeacherSessionResponse,
    TeacherRosterStudent,
    ManualAttendanceRequest,
    ManualAttendanceResponse,
    AdminManualReviewItem,
    AdminReviewRequest,
    AdminReviewResponse
)

from app.services.teacher_attendance_service import (
    get_teacher_profile,
    get_teacher_session,
    mark_manual_attendance
)


router = APIRouter(
    tags=["Phase 10 - Teacher and Admin Attendance"]
)


# TEACHER: ASSIGNED SESSIONS

@router.get(
    "/api/teacher/attendance/sessions",
    response_model=list[TeacherSessionResponse]
)
def get_teacher_sessions(
    db: Session = Depends(get_db),
    current_user: User = Depends(require_role("teacher"))
):
    teacher = get_teacher_profile(db, current_user)

    rows = db.query(
        AttendanceSession,
        CourseOffering,
        Course,
        ClassSection
    ).join(
        CourseOffering,
        CourseOffering.id == AttendanceSession.course_offering_id
    ).join(
        Course,
        Course.id == CourseOffering.course_id
    ).join(
        ClassSection,
        ClassSection.id == CourseOffering.section_id
    ).filter(
        CourseOffering.teacher_id == teacher.id
    ).order_by(
        AttendanceSession.session_date.desc(),
        AttendanceSession.start_time.desc()
    ).all()

    return [
        TeacherSessionResponse(
            session_id=session.id,
            course_offering_id=offering.id,
            course_code=course.course_code,
            course_name=course.course_name,
            section_name=section.section_name,
            session_date=session.session_date,
            start_time=session.start_time,
            end_time=session.end_time,
            status=session.status,
            grace_period_minutes=session.grace_period_minutes
        )
        for session, offering, course, section in rows
    ]


# TEACHER: SESSION ROSTER

@router.get(
    "/api/teacher/attendance/sessions/{session_id}/roster",
    response_model=list[TeacherRosterStudent]
)
def get_teacher_roster(
    session_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_role("teacher"))
):
    teacher = get_teacher_profile(db, current_user)

    session = get_teacher_session(
        db,
        teacher,
        session_id
    )

    rows = db.query(
        Student,
        User,
        AttendanceRecord
    ).join(
        User,
        User.id == Student.user_id
    ).join(
        Enrollment,
        Enrollment.student_id == Student.id
    ).outerjoin(
        AttendanceRecord,
        (
            AttendanceRecord.student_id == Student.id
        ) & (
            AttendanceRecord.attendance_session_id == session.id
        )
    ).filter(
        Enrollment.course_offering_id == session.course_offering_id,
        Enrollment.status == "active",
        Student.enrollment_status == "active"
    ).order_by(
        Student.registration_number
    ).all()

    return [
        TeacherRosterStudent(
            student_id=student.id,
            registration_number=student.registration_number,
            full_name=user.full_name,
            email=user.email,
            attendance_id=record.id if record else None,
            attendance_status=record.status if record else None,
            attendance_method=record.attendance_method if record else None
        )
        for student, user, record in rows
    ]


# TEACHER: MANUAL ATTENDANCE

@router.post(
    "/api/teacher/attendance/sessions/{session_id}/students/{student_id}/manual",
    response_model=ManualAttendanceResponse
)
def teacher_manual_attendance(
    session_id: int,
    student_id: int,
    data: ManualAttendanceRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_role("teacher"))
):
    record, manual_log = mark_manual_attendance(
        db=db,
        current_user=current_user,
        session_id=session_id,
        student_id=student_id,
        status=data.status,
        reason_code=data.reason_code,
        explanation=data.explanation
    )

    return ManualAttendanceResponse(
        success=True,
        message="Manual attendance saved and sent for admin review.",
        attendance_id=record.id,
        student_id=record.student_id,
        session_id=record.attendance_session_id,
        status=record.status,
        review_status=manual_log.review_status
    )


# ADMIN: PENDING MANUAL ATTENDANCE REVIEWS

@router.get(
    "/api/admin/attendance/manual-review",
    response_model=list[AdminManualReviewItem]
)
def get_manual_attendance_reviews(
    db: Session = Depends(get_db),
    current_user: User = Depends(require_role("admin"))
):
    rows = db.query(
        ManualAttendanceLog,
        AttendanceRecord,
        Student,
        User,
        Teacher,
        AttendanceSession,
        CourseOffering,
        Course
    ).join(
        AttendanceRecord,
        (
            AttendanceRecord.id == ManualAttendanceLog.attendance_record_id
        ) & (
            AttendanceRecord.student_id == ManualAttendanceLog.student_id
        )
    ).join(
        Student,
        Student.id == ManualAttendanceLog.student_id
    ).join(
        User,
        User.id == Student.user_id
    ).join(
        Teacher,
        Teacher.id == ManualAttendanceLog.teacher_id
    ).join(
        AttendanceSession,
        AttendanceSession.id == AttendanceRecord.attendance_session_id
    ).join(
        CourseOffering,
        CourseOffering.id == AttendanceSession.course_offering_id
    ).join(
        Course,
        Course.id == CourseOffering.course_id
    ).filter(
        ManualAttendanceLog.review_status == "pending"
    ).order_by(
        ManualAttendanceLog.created_at.desc()
    ).all()

    result = []

    for (
        log,
        record,
        student,
        student_user,
        teacher,
        session,
        offering,
        course
    ) in rows:

        teacher_user = db.query(User).filter(
            User.id == teacher.user_id
        ).first()

        result.append(
            AdminManualReviewItem(
                log_id=log.id,
                attendance_id=record.id,
                student_id=student.id,
                registration_number=student.registration_number,
                student_name=student_user.full_name,
                teacher_id=teacher.id,
                teacher_name=(
                    teacher_user.full_name
                    if teacher_user else "Unknown"
                ),
                session_id=session.id,
                course_code=course.course_code,
                course_name=course.course_name,
                attendance_status=record.status,
                reason_code=log.reason_code,
                explanation=log.explanation,
                review_status=log.review_status,
                created_at=log.created_at
            )
        )

    return result


# ADMIN: REVIEW MANUAL ATTENDANCE

@router.post(
    "/api/admin/attendance/manual-review/{log_id}",
    response_model=AdminReviewResponse
)
def review_manual_attendance(
    log_id: int,
    data: AdminReviewRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_role("admin"))
):
    if data.decision not in ["reviewed", "disputed"]:
        raise HTTPException(
            status_code=400,
            detail="Decision must be reviewed or disputed."
        )

    log = db.query(ManualAttendanceLog).filter(
        ManualAttendanceLog.id == log_id
    ).first()

    if not log:
        raise HTTPException(
            status_code=404,
            detail="Manual attendance log not found."
        )

    if log.review_status != "pending":
        raise HTTPException(
            status_code=409,
            detail="This attendance record has already been reviewed."
        )

    record = db.query(AttendanceRecord).filter(
        AttendanceRecord.id == log.attendance_record_id,
        AttendanceRecord.student_id == log.student_id
    ).first()

    if not record:
        raise HTTPException(
            status_code=404,
            detail="Attendance record not found."
        )

    now = datetime.now()

    log.review_status = data.decision
    log.reviewed_by = current_user.id
    log.reviewed_at = now

    record.manual_review_status = data.decision
    if data.decision == "disputed":
        record.status = "absent"

    db.add(
        AuditLog(
            user_id=current_user.id,
            action="admin_manual_attendance_reviewed",
            entity_type="manual_attendance_log",
            entity_id=log.id,
            details={
                "attendance_id": record.id,
                "student_id": log.student_id,
                "decision": data.decision,
                "review_note": data.review_note
            }
        )
    )

    db.commit()

    return AdminReviewResponse(
        success=True,
        message="Manual attendance review saved.",
        log_id=log.id,
        review_status=log.review_status
    )