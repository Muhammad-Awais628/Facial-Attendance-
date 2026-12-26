from io import BytesIO

from fastapi import APIRouter, Depends, HTTPException, Query
from fastapi.responses import StreamingResponse
from sqlalchemy.orm import Session
from sqlalchemy import desc

from app.dependencies.database import get_db
from app.dependencies.auth import get_current_user, require_role

from app.models.users import User, Student, Teacher
from app.models.system import Notification
from app.services.email_delivery_service import process_pending_emails

from app.services.attendance_report_service import (
    get_attendance_reports,
)
from app.services.report_export_service import (
    create_excel_report,
    create_pdf_report,
)
from app.services.attendance_alert_service import (
    generate_low_attendance_alerts,
)

router = APIRouter(tags=["Reports and Notifications"])


def get_student_id(db: Session, user: User) -> int:

    student = db.query(Student).filter(
        Student.user_id == user.id
    ).first()

    if not student:
        raise HTTPException(
            status_code=404,
            detail="Student profile not found.",
        )

    return student.id


def get_teacher_id(db: Session, user: User) -> int:

    teacher = db.query(Teacher).filter(
        Teacher.user_id == user.id
    ).first()

    if not teacher:
        raise HTTPException(
            status_code=404,
            detail="Teacher profile not found.",
        )

    return teacher.id


def export_response(reports: list[dict], file_type: str):

    if file_type == "excel":
        output = create_excel_report(reports)

        return StreamingResponse(
            output,
            media_type=(
                "application/vnd.openxmlformats-officedocument."
                "spreadsheetml.sheet"
            ),
            headers={
                "Content-Disposition":
                    'attachment; filename="attendance_report.xlsx"'
            },
        )

    if file_type == "pdf":
        output = create_pdf_report(reports)

        return StreamingResponse(
            output,
            media_type="application/pdf",
            headers={
                "Content-Disposition":
                    'attachment; filename="attendance_report.pdf"'
            },
        )

    raise HTTPException(
        status_code=400,
        detail="File type must be excel or pdf.",
    )


# STUDENT REPORT

@router.get("/api/student/reports/attendance")
def student_report(
    db: Session = Depends(get_db),
    current_user: User = Depends(require_role("student")),
):

    student_id = get_student_id(db, current_user)

    reports = get_attendance_reports(
        db,
        student_id=student_id,
    )

    return {
        "success": True,
        "count": len(reports),
        "reports": reports,
    }


@router.get("/api/student/reports/attendance/export/{file_type}")
def student_report_export(
    file_type: str,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_role("student")),
):

    student_id = get_student_id(db, current_user)

    reports = get_attendance_reports(
        db,
        student_id=student_id,
    )

    return export_response(reports, file_type)


# TEACHER REPORT

@router.get("/api/teacher/reports/attendance")
def teacher_report(
    course_offering_id: int | None = Query(default=None),
    db: Session = Depends(get_db),
    current_user: User = Depends(require_role("teacher")),
):

    teacher_id = get_teacher_id(db, current_user)

    reports = get_attendance_reports(
        db,
        teacher_id=teacher_id,
        course_offering_id=course_offering_id,
    )

    return {
        "success": True,
        "count": len(reports),
        "reports": reports,
    }


@router.get("/api/teacher/reports/attendance/export/{file_type}")
def teacher_report_export(
    file_type: str,
    course_offering_id: int | None = Query(default=None),
    db: Session = Depends(get_db),
    current_user: User = Depends(require_role("teacher")),
):

    teacher_id = get_teacher_id(db, current_user)

    reports = get_attendance_reports(
        db,
        teacher_id=teacher_id,
        course_offering_id=course_offering_id,
    )

    return export_response(reports, file_type)


# ADMIN REPORT

@router.get("/api/admin/reports/attendance")
def admin_report(
    course_offering_id: int | None = Query(default=None),
    db: Session = Depends(get_db),
    current_user: User = Depends(require_role("admin")),
):

    reports = get_attendance_reports(
        db,
        course_offering_id=course_offering_id,
    )

    return {
        "success": True,
        "count": len(reports),
        "reports": reports,
    }


@router.get("/api/admin/reports/attendance/export/{file_type}")
def admin_report_export(
    file_type: str,
    course_offering_id: int | None = Query(default=None),
    db: Session = Depends(get_db),
    current_user: User = Depends(require_role("admin")),
):

    reports = get_attendance_reports(
        db,
        course_offering_id=course_offering_id,
    )

    return export_response(reports, file_type)


# NOTIFICATIONS: LIST CURRENT USER'S NOTIFICATIONS

@router.get("/api/notifications")
def list_notifications(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):

    notifications = (
        db.query(Notification)
        .filter(Notification.user_id == current_user.id)
        .order_by(desc(Notification.created_at))
        .all()
    )

    return {
        "success": True,
        "count": len(notifications),
        "unread_count": sum(
            1 for item in notifications if not item.is_read
        ),
        "notifications": [
            {
                "id": item.id,
                "title": item.title,
                "message": item.message,
                "notification_type": item.notification_type,
                "is_read": item.is_read,
                "created_at": item.created_at,
            }
            for item in notifications
        ],
    }


# NOTIFICATIONS: MARK ONE AS READ

@router.patch("/api/notifications/{notification_id}/read")
def mark_notification_read(
    notification_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):

    notification = (
        db.query(Notification)
        .filter(
            Notification.id == notification_id,
            Notification.user_id == current_user.id,
        )
        .first()
    )

    if not notification:
        raise HTTPException(
            status_code=404,
            detail="Notification not found.",
        )

    notification.is_read = True
    db.commit()

    return {
        "success": True,
        "message": "Notification marked as read.",
    }


# NOTIFICATIONS: MARK ALL AS READ

@router.patch("/api/notifications/read-all")
def mark_all_notifications_read(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):

    notifications = (
        db.query(Notification)
        .filter(
            Notification.user_id == current_user.id,
            Notification.is_read.is_(False),
        )
        .all()
    )

    for notification in notifications:
        notification.is_read = True

    db.commit()

    return {
        "success": True,
        "updated": len(notifications),
    }

@router.post("/api/admin/notifications/low-attendance/generate")
def generate_low_attendance_notifications(
    db: Session = Depends(get_db),
    current_user: User = Depends(require_role("admin")),
):

    result = generate_low_attendance_alerts(db)

    email_result = process_pending_emails(db)

    return {
        "success": True,
        "message": "Low-attendance alerts processed.",
        **result,
        "email_delivery": email_result
    }