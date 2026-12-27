from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session

from app.dependencies.database import get_db
from app.dependencies.auth import require_role

from app.models.users import User
from app.models.users import Student, Teacher
from app.models.academics import Program, ClassSection

from app.schemas.user_management import (
    StudentCreate,
    TeacherCreate,
    UserUpdate,
    UserStatusUpdate,
    UserResponse,
    UserListResponse
)

from app.utils.identity import (
    normalize_email,
    is_student_email,
    is_teacher_email,
    is_admin_email
)

from app.utils.security import hash_password


router = APIRouter(
    prefix="/api/admin/users",
    tags=["Admin User Management"]
)


def ensure_unique_email(
    db: Session,
    email: str
):
    existing_user = (
        db.query(User)
        .filter(User.email == email)
        .first()
    )

    if existing_user:
        raise HTTPException(
            status_code=409,
            detail="This email is already registered."
        )


def ensure_unique_registration(
    db: Session,
    registration_number: str
):
    existing_student = (
        db.query(Student)
        .filter(
            Student.registration_number
            == registration_number
        )
        .first()
    )

    if existing_student:
        raise HTTPException(
            status_code=409,
            detail="Registration number already exists."
        )


def ensure_unique_employee_id(
    db: Session,
    employee_id: str
):
    existing_teacher = (
        db.query(Teacher)
        .filter(
            Teacher.employee_id == employee_id
        )
        .first()
    )

    if existing_teacher:
        raise HTTPException(
            status_code=409,
            detail="Employee ID already exists."
        )


@router.post(
    "/students",
    response_model=UserResponse,
    status_code=201
)
def create_student(
    data: StudentCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(
        require_role("admin")
    )
):
    email = normalize_email(str(data.email))

    registration_number = (
        data.registration_number.strip().upper()
    )

    if not is_student_email(email):
        raise HTTPException(
            status_code=400,
            detail="Invalid UCP student email format."
        )

    if is_admin_email(email):
        raise HTTPException(
            status_code=400,
            detail="Admin email cannot be used for a student."
        )

    program = db.get(Program, data.program_id)
    if not program or program.department_id != data.department_id:
        raise HTTPException(400, "This program is not in the selected department.")
    if data.section_id is not None:
        section = db.get(ClassSection, data.section_id)
        if not section or section.program_id != data.program_id:
            raise HTTPException(400, "This section is not in the selected program.")

    ensure_unique_email(db, email)

    ensure_unique_registration(
        db,
        registration_number
    )

    new_user = User(
        full_name=data.full_name.strip(),
        email=email,
        password_hash=hash_password(data.password),
        role="student",
        is_active=True
    )

    try:
        db.add(new_user)
        db.flush()

        new_student = Student(
            user_id=new_user.id,
            registration_number=registration_number,
            department_id=data.department_id,
            program_id=data.program_id,
            section_id=data.section_id
        )

        db.add(new_student)

        db.commit()
        db.refresh(new_user)

        return new_user

    except Exception:
        db.rollback()
        raise


@router.post(
    "/teachers",
    response_model=UserResponse,
    status_code=201
)
def create_teacher(
    data: TeacherCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(
        require_role("admin")
    )
):
    email = normalize_email(str(data.email))

    employee_id = data.employee_id.strip().upper()

    if not is_teacher_email(email):
        raise HTTPException(
            status_code=400,
            detail="Invalid UCP teacher email format."
        )

    if is_admin_email(email):
        raise HTTPException(
            status_code=400,
            detail="Admin email cannot be used for a teacher."
        )

    ensure_unique_email(db, email)

    ensure_unique_employee_id(
        db,
        employee_id
    )

    new_user = User(
        full_name=data.full_name.strip(),
        email=email,
        password_hash=hash_password(data.password),
        role="teacher",
        is_active=True
    )

    try:
        db.add(new_user)
        db.flush()

        new_teacher = Teacher(
            user_id=new_user.id,
            employee_id=employee_id,
            department_id=data.department_id
        )

        db.add(new_teacher)

        db.commit()
        db.refresh(new_user)

        return new_user

    except Exception:
        db.rollback()
        raise


@router.get(
    "",
    response_model=UserListResponse
)
def list_users(
    search: str = Query(
        default="",
        max_length=100
    ),

    role: str = Query(
        default="all",
        pattern="^(all|student|teacher|admin)$"
    ),

    page: int = Query(
        default=1,
        ge=1
    ),

    page_size: int = Query(
        default=20,
        ge=1,
        le=100
    ),

    db: Session = Depends(get_db),

    current_user: User = Depends(
        require_role("admin")
    )
):
    query = db.query(User)

    if role != "all":
        query = query.filter(
            User.role == role
        )

    if search.strip():
        search_value = f"%{search.strip()}%"

        query = query.filter(
            (User.full_name.ilike(search_value))
            | (User.email.ilike(search_value))
        )

    total = query.count()

    users = (
        query.order_by(User.id.desc())
        .offset((page - 1) * page_size)
        .limit(page_size)
        .all()
    )

    return {
        "total": total,
        "users": users
    }


@router.get(
    "/{user_id}",
    response_model=UserResponse
)
def get_user(
    user_id: int,

    db: Session = Depends(get_db),

    current_user: User = Depends(
        require_role("admin")
    )
):
    user = (
        db.query(User)
        .filter(User.id == user_id)
        .first()
    )

    if not user:
        raise HTTPException(
            status_code=404,
            detail="User not found."
        )

    return user


@router.patch(
    "/{user_id}",
    response_model=UserResponse
)
def update_user(
    user_id: int,
    data: UserUpdate,

    db: Session = Depends(get_db),

    current_user: User = Depends(
        require_role("admin")
    )
):
    user = (
        db.query(User)
        .filter(User.id == user_id)
        .first()
    )

    if not user:
        raise HTTPException(
            status_code=404,
            detail="User not found."
        )

    if user.role == "admin":
        raise HTTPException(
            status_code=403,
            detail="Admin account cannot be edited here."
        )

    user.full_name = data.full_name.strip()

    db.commit()
    db.refresh(user)

    return user


@router.patch(
    "/{user_id}/status",
    response_model=UserResponse
)
def update_user_status(
    user_id: int,
    data: UserStatusUpdate,

    db: Session = Depends(get_db),

    current_user: User = Depends(
        require_role("admin")
    )
):
    user = (
        db.query(User)
        .filter(User.id == user_id)
        .first()
    )

    if not user:
        raise HTTPException(
            status_code=404,
            detail="User not found."
        )

    if user.role == "admin":
        raise HTTPException(
            status_code=403,
            detail="Admin account status cannot be changed here."
        )

    user.is_active = data.is_active

    db.commit()
    db.refresh(user)

    return user