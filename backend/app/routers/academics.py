
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.dependencies.database import get_db
from app.dependencies.auth import require_role

from app.models.academics import (
    Department,
    AcademicTerm,
    Program,
    ClassSection,
    Course,
    CourseOffering,
    Enrollment,
)

from app.models.attendance import AttendanceSession, ClassTimetable
from app.models.users import Student, Teacher
from app.models.users import User

from app.schemas.academics import (
    DepartmentCreate,
    DepartmentUpdate,
    DepartmentResponse,
    AcademicTermCreate,
    AcademicTermUpdate,
    AcademicTermResponse,
    ProgramCreate,
    ProgramUpdate,
    ProgramResponse,
    ClassSectionCreate,
    ClassSectionUpdate,
    ClassSectionResponse,
    CourseCreate,
    CourseUpdate,
    CourseResponse,
    CourseOfferingCreate,
    CourseOfferingUpdate,
    CourseOfferingResponse,
    EnrollmentCreate,
    EnrollmentUpdate,
    EnrollmentResponse,
)


router = APIRouter(
    prefix="/api/admin/academics",
    tags=["Academic Management"],
    dependencies=[Depends(require_role("admin"))],
)


# COMMON FUNCTIONS

def get_record(db: Session, model, record_id: int):
    record = db.get(model, record_id)

    if record is None:
        raise HTTPException(
            status_code=404,
            detail=f"{model.__name__} record not found"
        )

    return record


def validate_reference(
    db: Session,
    model,
    record_id: int,
    label: str
):
    if db.get(model, record_id) is None:
        raise HTTPException(
            status_code=400,
            detail=f"Invalid {label} ID: {record_id}"
        )

FRIENDLY_ERRORS = {
    "uq_offering_course_section_term": "This course is already assigned to this section for this term.",
    "uq_student_course_term": "This student already takes this course in this term.",
    "uq_section_name": "This section already exists for this program and term.",
    "uq_department_name": "A department with this name already exists.",
    "uq_department_code": "A department with this code already exists.",
    "uq_program_code": "A program with this code already exists.",
    "uq_program_name": "A program with this name already exists.",
    "uq_course_code": "A course with this code already exists.",
    "uq_term_name": "A term with this name already exists.",
}


def friendly_error(error: IntegrityError) -> str:
    name = getattr(getattr(error.orig, "diag", None), "constraint_name", None)
    return FRIENDLY_ERRORS.get(
        name, "This record is a duplicate or breaks a database rule."
    )


def save_record(db: Session, record):
    try:
        db.add(record)
        db.commit()
        db.refresh(record)
        return record

    except IntegrityError as error:
        db.rollback()
        raise HTTPException(status_code=409, detail=friendly_error(error))


def update_record(db: Session, record, data: dict):
    for key, value in data.items():
        setattr(record, key, value)

    try:
        db.commit()
        db.refresh(record)
        return record

    except IntegrityError as error:
        db.rollback()
        raise HTTPException(status_code=409, detail=friendly_error(error))


def delete_record(db: Session, record):
    try:
        db.delete(record)
        db.commit()

    except IntegrityError:
        db.rollback()

        raise HTTPException(
            status_code=409,
            detail=(
                "This record is being used by other records "
                "and cannot be deleted."
            )
        )

    return {
        "success": True,
        "message": "Record deleted successfully"
    }


@router.get("/lookups")
def lookups(db: Session = Depends(get_db)):
    def rows(model):
        return db.scalars(select(model).order_by(model.id)).all()

    courses = {c.id: c for c in rows(Course)}
    sections = {s.id: s for s in rows(ClassSection)}
    terms = {t.id: t for t in rows(AcademicTerm)}
    names = dict(db.execute(select(User.id, User.full_name)).all())

    return {
        "departments": [{"id": d.id, "label": f"{d.department_code} - {d.department_name}"}
                        for d in rows(Department)],
        "programs": [{"id": p.id, "label": f"{p.program_code} - {p.program_name}",
                      "department_id": p.department_id} for p in rows(Program)],
        "terms": [{"id": t.id, "label": t.term_name} for t in terms.values()],
        "sections": [{"id": s.id, "label": s.section_name, "program_id": s.program_id}
                     for s in sections.values()],
        "courses": [{"id": c.id, "label": f"{c.course_code} - {c.course_name}"}
                    for c in courses.values()],
        "teachers": [{"id": t.id, "label": f"{names[t.user_id]} ({t.employee_id})"}
                     for t in rows(Teacher)],
        "students": [{"id": s.id, "label": f"{s.registration_number} - {names[s.user_id]}"}
                     for s in rows(Student)],
        "offerings": [{"id": o.id, "label": " | ".join([
                          courses[o.course_id].course_code,
                          sections[o.section_id].section_name,
                          terms[o.academic_term_id].term_name])}
                      for o in rows(CourseOffering)],
    }

# DEPARTMENTS

@router.get(
    "/departments",
    response_model=list[DepartmentResponse]
)
def list_departments(db: Session = Depends(get_db)):
    return db.scalars(
        select(Department).order_by(Department.id)
    ).all()


@router.post(
    "/departments",
    response_model=DepartmentResponse,
    status_code=201
)
def create_department(
    data: DepartmentCreate,
    db: Session = Depends(get_db)
):
    record = Department(
        department_name=data.department_name.strip(),
        department_code=data.department_code.strip().upper()
    )

    return save_record(db, record)


@router.put(
    "/departments/{record_id}",
    response_model=DepartmentResponse
)
def edit_department(
    record_id: int,
    data: DepartmentUpdate,
    db: Session = Depends(get_db)
):
    record = get_record(db, Department, record_id)

    values = data.model_dump(exclude_unset=True)

    if values.get("department_name"):
        values["department_name"] = (
            values["department_name"].strip()
        )

    if values.get("department_code"):
        values["department_code"] = (
            values["department_code"].strip().upper()
        )

    return update_record(db, record, values)


@router.delete("/departments/{record_id}")
def remove_department(
    record_id: int,
    db: Session = Depends(get_db)
):
    record = get_record(db, Department, record_id)
    return delete_record(db, record)


# ACADEMIC TERMS

@router.get(
    "/terms",
    response_model=list[AcademicTermResponse]
)
def list_terms(db: Session = Depends(get_db)):
    return db.scalars(
        select(AcademicTerm).order_by(
            AcademicTerm.start_date.desc()
        )
    ).all()


@router.post(
    "/terms",
    response_model=AcademicTermResponse,
    status_code=201
)
def create_term(
    data: AcademicTermCreate,
    db: Session = Depends(get_db)
):
    if data.end_date < data.start_date:
        raise HTTPException(
            status_code=400,
            detail="End date cannot be earlier than start date"
        )

    if data.status not in [
        "upcoming",
        "active",
        "completed"
    ]:
        raise HTTPException(
            status_code=400,
            detail="Invalid academic term status"
        )

    record = AcademicTerm(**data.model_dump())

    return save_record(db, record)


@router.put(
    "/terms/{record_id}",
    response_model=AcademicTermResponse
)
def edit_term(
    record_id: int,
    data: AcademicTermUpdate,
    db: Session = Depends(get_db)
):
    record = get_record(db, AcademicTerm, record_id)

    values = data.model_dump(exclude_unset=True)

    start_date = values.get(
        "start_date",
        record.start_date
    )

    end_date = values.get(
        "end_date",
        record.end_date
    )

    if end_date < start_date:
        raise HTTPException(
            status_code=400,
            detail="End date cannot be earlier than start date"
        )

    if values.get("status") not in [
        None,
        "upcoming",
        "active",
        "completed"
    ]:
        raise HTTPException(
            status_code=400,
            detail="Invalid academic term status"
        )

    return update_record(db, record, values)


@router.delete("/terms/{record_id}")
def remove_term(
    record_id: int,
    db: Session = Depends(get_db)
):
    record = get_record(db, AcademicTerm, record_id)
    return delete_record(db, record)


# PROGRAMS

@router.get(
    "/programs",
    response_model=list[ProgramResponse]
)
def list_programs(db: Session = Depends(get_db)):
    return db.scalars(
        select(Program).order_by(Program.id)
    ).all()


@router.post(
    "/programs",
    response_model=ProgramResponse,
    status_code=201
)
def create_program(
    data: ProgramCreate,
    db: Session = Depends(get_db)
):
    validate_reference(
        db,
        Department,
        data.department_id,
        "department"
    )

    record = Program(**data.model_dump())

    return save_record(db, record)


@router.put(
    "/programs/{record_id}",
    response_model=ProgramResponse
)
def edit_program(
    record_id: int,
    data: ProgramUpdate,
    db: Session = Depends(get_db)
):
    record = get_record(db, Program, record_id)

    values = data.model_dump(exclude_unset=True)

    if values.get("department_id") is not None:
        validate_reference(
            db,
            Department,
            values["department_id"],
            "department"
        )

    if values.get("program_code"):
        values["program_code"] = (
            values["program_code"].strip().upper()
        )

    return update_record(db, record, values)


@router.delete("/programs/{record_id}")
def remove_program(
    record_id: int,
    db: Session = Depends(get_db)
):
    record = get_record(db, Program, record_id)
    return delete_record(db, record)


# CLASS SECTIONS

@router.get(
    "/sections",
    response_model=list[ClassSectionResponse]
)
def list_sections(db: Session = Depends(get_db)):
    return db.scalars(
        select(ClassSection).order_by(ClassSection.id)
    ).all()


@router.post(
    "/sections",
    response_model=ClassSectionResponse,
    status_code=201
)
def create_section(
    data: ClassSectionCreate,
    db: Session = Depends(get_db)
):
    validate_reference(
        db,
        Program,
        data.program_id,
        "program"
    )

    if data.academic_term_id is not None:
        validate_reference(
            db,
            AcademicTerm,
            data.academic_term_id,
            "academic term"
        )

    record = ClassSection(**data.model_dump())

    return save_record(db, record)


@router.put(
    "/sections/{record_id}",
    response_model=ClassSectionResponse
)
def edit_section(
    record_id: int,
    data: ClassSectionUpdate,
    db: Session = Depends(get_db)
):
    record = get_record(db, ClassSection, record_id)

    values = data.model_dump(exclude_unset=True)

    if values.get("program_id") is not None:
        validate_reference(
            db,
            Program,
            values["program_id"],
            "program"
        )

    if values.get("academic_term_id") is not None:
        validate_reference(
            db,
            AcademicTerm,
            values["academic_term_id"],
            "academic term"
        )

    return update_record(db, record, values)


@router.delete("/sections/{record_id}")
def remove_section(
    record_id: int,
    db: Session = Depends(get_db)
):
    record = get_record(db, ClassSection, record_id)
    return delete_record(db, record)


# COURSES

@router.get(
    "/courses",
    response_model=list[CourseResponse]
)
def list_courses(db: Session = Depends(get_db)):
    return db.scalars(
        select(Course).order_by(Course.course_code)
    ).all()


@router.post(
    "/courses",
    response_model=CourseResponse,
    status_code=201
)
def create_course(
    data: CourseCreate,
    db: Session = Depends(get_db)
):
    if data.department_id is not None:
        validate_reference(
            db,
            Department,
            data.department_id,
            "department"
        )

    values = data.model_dump()
    values["course_code"] = values["course_code"].strip().upper()

    record = Course(**values)

    return save_record(db, record)


@router.put(
    "/courses/{record_id}",
    response_model=CourseResponse
)
def edit_course(
    record_id: int,
    data: CourseUpdate,
    db: Session = Depends(get_db)
):
    record = get_record(db, Course, record_id)

    values = data.model_dump(exclude_unset=True)

    if values.get("department_id") is not None:
        validate_reference(
            db,
            Department,
            values["department_id"],
            "department"
        )

    if values.get("course_code"):
        values["course_code"] = (
            values["course_code"].strip().upper()
        )

    return update_record(db, record, values)


@router.delete("/courses/{record_id}")
def remove_course(
    record_id: int,
    db: Session = Depends(get_db)
):
    record = get_record(db, Course, record_id)
    return delete_record(db, record)


# COURSE OFFERINGS

@router.get(
    "/offerings",
    response_model=list[CourseOfferingResponse]
)
def list_offerings(db: Session = Depends(get_db)):
    return db.scalars(
        select(CourseOffering).order_by(CourseOffering.id)
    ).all()


@router.post(
    "/offerings",
    response_model=CourseOfferingResponse,
    status_code=201
)
def create_offering(
    data: CourseOfferingCreate,
    db: Session = Depends(get_db)
):
    validate_reference(db, Course, data.course_id, "course")
    validate_reference(db, Teacher, data.teacher_id, "teacher")
    validate_reference(db, ClassSection, data.section_id, "section")
    validate_reference(
        db,
        AcademicTerm,
        data.academic_term_id,
        "academic term"
    )

    record = CourseOffering(**data.model_dump())

    return save_record(db, record)



@router.put(
    "/offerings/{record_id}",
    response_model=CourseOfferingResponse
)
def edit_offering(
    record_id: int,
    data: CourseOfferingUpdate,
    db: Session = Depends(get_db)
):
    record = get_record(db, CourseOffering, record_id)

    values = data.model_dump(exclude_unset=True)

    # Validate foreign key references
    reference_fields = {
        "course_id": (Course, "course"),
        "teacher_id": (Teacher, "teacher"),
        "section_id": (ClassSection, "section"),
        "academic_term_id": (AcademicTerm, "academic term")
    }

    for field, (model, label) in reference_fields.items():
        if values.get(field) is not None:
            validate_reference(
                db,
                model,
                values[field],
                label
            )

    # Check whether teacher or section is changing
    timetable_changed = any(
        values.get(key) is not None
        and values[key] != getattr(record, key)
        for key in ("teacher_id", "section_id")
    )

    # Prevent changes when an active timetable exists
    if timetable_changed:
        active_timetable = db.scalar(
            select(ClassTimetable.id).where(
                ClassTimetable.course_offering_id == record.id,
                ClassTimetable.is_active.is_(True)
            ).limit(1)
        )

        if active_timetable:
            raise HTTPException(
                status_code=409,
                detail=(
                    "Deactivate this offering's timetable first, "
                    "then change it."
                )
            )

    # Check whether course, section or term is changing
    academic_details_changed = any(
        values.get(key) is not None
        and values[key] != getattr(record, key)
        for key in (
            "course_id",
            "section_id",
            "academic_term_id"
        )
    )

    # Prevent changes when attendance sessions already exist
    if academic_details_changed:
        existing_attendance = db.scalar(
            select(AttendanceSession.id).where(
                AttendanceSession.course_offering_id == record.id
            ).limit(1)
        )

        if existing_attendance:
            raise HTTPException(
                status_code=409,
                detail=(
                    "This offering has lectures. "
                    "Create a new offering instead."
                )
            )

    return update_record(db, record, values)


@router.delete("/offerings/{record_id}")
def remove_offering(
    record_id: int,
    db: Session = Depends(get_db)
):
    record = get_record(db, CourseOffering, record_id)
    return delete_record(db, record)


# ENROLLMENTS

@router.get(
    "/enrollments",
    response_model=list[EnrollmentResponse]
)
def list_enrollments(db: Session = Depends(get_db)):
    return db.scalars(
        select(Enrollment).order_by(Enrollment.id)
    ).all()


@router.post(
    "/enrollments",
    response_model=EnrollmentResponse,
    status_code=201
)
def create_enrollment(
    data: EnrollmentCreate,
    db: Session = Depends(get_db)
):
    validate_reference(
        db,
        Student,
        data.student_id,
        "student"
    )

    validate_reference(
        db,
        CourseOffering,
        data.course_offering_id,
        "course offering"
    )

    if data.status not in [
        "active",
        "dropped",
        "completed"
    ]:
        raise HTTPException(
            status_code=400,
            detail="Invalid enrollment status"
        )

    record = Enrollment(**data.model_dump())

    return save_record(db, record)


@router.put(
    "/enrollments/{record_id}",
    response_model=EnrollmentResponse
)
def edit_enrollment(
    record_id: int,
    data: EnrollmentUpdate,
    db: Session = Depends(get_db)
):
    record = get_record(db, Enrollment, record_id)

    values = data.model_dump(exclude_unset=True)

    if values.get("status") not in [
        None,
        "active",
        "dropped",
        "completed"
    ]:
        raise HTTPException(
            status_code=400,
            detail="Invalid enrollment status"
        )

    return update_record(db, record, values)


@router.delete("/enrollments/{record_id}")
def remove_enrollment(
    record_id: int,
    db: Session = Depends(get_db)
):
    record = get_record(db, Enrollment, record_id)
    return delete_record(db, record)
