from decimal import Decimal, ROUND_HALF_UP

from sqlalchemy.orm import Session

from app.models.users import Student, User
from app.models.academics import (
    Enrollment,
    CourseOffering,
    Course,
    ClassSection,
    AcademicTerm,
)
from app.models.attendance import (
    AttendanceSession,
    AttendanceRecord,
)


def calculate_student_report(
    db: Session,
    enrollment: Enrollment,
) -> dict:

    student = (
        db.query(Student)
        .filter(Student.id == enrollment.student_id)
        .first()
    )

    if not student:
        return None

    user = (
        db.query(User)
        .filter(User.id == student.user_id)
        .first()
    )

    offering = (
        db.query(CourseOffering)
        .filter(
            CourseOffering.id == enrollment.course_offering_id
        )
        .first()
    )

    if not user or not offering:
        return None

    course = db.query(Course).filter(
        Course.id == offering.course_id
    ).first()

    section = db.query(ClassSection).filter(
        ClassSection.id == offering.section_id
    ).first()

    term = db.query(AcademicTerm).filter(
        AcademicTerm.id == offering.academic_term_id
    ).first()

    sessions = (
        db.query(AttendanceSession)
        .filter(
            AttendanceSession.course_offering_id == offering.id,
            AttendanceSession.status == "completed",
            AttendanceSession.session_date >= enrollment.enrollment_date,
        )
        .all()
    )

    session_ids = [session.id for session in sessions]

    records = []

    if session_ids:
        records = (
            db.query(AttendanceRecord)
            .filter(
                AttendanceRecord.student_id == student.id,
                AttendanceRecord.attendance_session_id.in_(
                    session_ids
                ),
            )
            .all()
        )

    counts = {
        "present": 0,
        "late": 0,
        "absent": 0,
        "excused": 0,
    }

    for record in records:
        if record.status in counts:
            counts[record.status] += 1

    # A completed session without an attendance record is absent.
    counts["absent"] += max(0, len(sessions) - len(records))

    total_eligible = len(sessions) - counts["excused"]
    attended = counts["present"] + counts["late"]

    if total_eligible:
        percentage = (
            Decimal(attended) / Decimal(total_eligible)
            * Decimal("100")
        ).quantize(
            Decimal("0.01"),
            rounding=ROUND_HALF_UP,
        )
    else:
        percentage = Decimal("0.00")

    threshold = Decimal(str(offering.attendance_threshold))

    return {
        "student_id": student.id,
        "student_name": user.full_name,
        "registration_number": student.registration_number,
        "email": user.email,
        "course_offering_id": offering.id,
        "course_code": course.course_code if course else "",
        "course_name": course.course_name if course else "",
        "section": section.section_name if section else "",
        "academic_term": term.term_name if term else "",
        "total_sessions": len(sessions),
        "present": counts["present"],
        "late": counts["late"],
        "absent": counts["absent"],
        "excused": counts["excused"],
        "attendance_percentage": float(percentage),
        "attendance_threshold": float(threshold),
        "below_threshold": percentage < threshold,
    }


def get_attendance_reports(
    db: Session,
    student_id: int | None = None,
    teacher_id: int | None = None,
    course_offering_id: int | None = None,
) -> list[dict]:

    query = (
        db.query(Enrollment)
        .join(
            CourseOffering,
            Enrollment.course_offering_id == CourseOffering.id,
        )
        .join(
            Student,
            Enrollment.student_id == Student.id,
        )
        .filter(
            Enrollment.status == "active",
            Student.enrollment_status == "active",
        )
    )

    if student_id is not None:
        query = query.filter(Student.id == student_id)

    if teacher_id is not None:
        query = query.filter(
            CourseOffering.teacher_id == teacher_id
        )

    if course_offering_id is not None:
        query = query.filter(
            CourseOffering.id == course_offering_id
        )

    enrollments = query.all()

    reports = []

    for enrollment in enrollments:
        report = calculate_student_report(db, enrollment)

        if report:
            reports.append(report)

    return reports