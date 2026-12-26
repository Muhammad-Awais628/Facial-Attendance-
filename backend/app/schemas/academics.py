
from datetime import date
from typing import Optional

from pydantic import BaseModel, Field, ConfigDict


# DEPARTMENT

class DepartmentCreate(BaseModel):
    department_name: str = Field(min_length=2, max_length=100)
    department_code: str = Field(min_length=2, max_length=20)


class DepartmentUpdate(BaseModel):
    department_name: Optional[str] = Field(
        default=None,
        min_length=2,
        max_length=100
    )

    department_code: Optional[str] = Field(
        default=None,
        min_length=2,
        max_length=20
    )


class DepartmentResponse(BaseModel):
    id: int
    department_name: str
    department_code: str

    model_config = ConfigDict(from_attributes=True)


# ACADEMIC TERM

class AcademicTermCreate(BaseModel):
    term_name: str = Field(min_length=2, max_length=50)
    start_date: date
    end_date: date
    status: str = "upcoming"


class AcademicTermUpdate(BaseModel):
    term_name: Optional[str] = Field(
        default=None,
        min_length=2,
        max_length=50
    )

    start_date: Optional[date] = None
    end_date: Optional[date] = None
    status: Optional[str] = None


class AcademicTermResponse(BaseModel):
    id: int
    term_name: str
    start_date: date
    end_date: date
    status: Optional[str]

    model_config = ConfigDict(from_attributes=True)


# PROGRAM

class ProgramCreate(BaseModel):
    program_name: str = Field(min_length=2, max_length=100)
    program_code: str = Field(min_length=2, max_length=20)
    department_id: int
    duration_years: Optional[int] = Field(default=None, gt=0)


class ProgramUpdate(BaseModel):
    program_name: Optional[str] = Field(
        default=None,
        min_length=2,
        max_length=100
    )

    program_code: Optional[str] = Field(
        default=None,
        min_length=2,
        max_length=20
    )

    department_id: Optional[int] = None
    duration_years: Optional[int] = Field(default=None, gt=0)


class ProgramResponse(BaseModel):
    id: int
    program_name: str
    program_code: str
    department_id: int
    duration_years: Optional[int]

    model_config = ConfigDict(from_attributes=True)


# CLASS SECTION

class ClassSectionCreate(BaseModel):
    section_name: str = Field(min_length=1, max_length=30)
    program_id: int
    semester_number: int = Field(gt=0)
    academic_term_id: Optional[int] = None


class ClassSectionUpdate(BaseModel):
    section_name: Optional[str] = Field(
        default=None,
        min_length=1,
        max_length=30
    )

    program_id: Optional[int] = None
    semester_number: Optional[int] = Field(default=None, gt=0)
    academic_term_id: Optional[int] = None


class ClassSectionResponse(BaseModel):
    id: int
    section_name: str
    program_id: int
    semester_number: int
    academic_term_id: Optional[int]

    model_config = ConfigDict(from_attributes=True)


# COURSE

class CourseCreate(BaseModel):
    course_code: str = Field(min_length=2, max_length=30)
    course_name: str = Field(min_length=2, max_length=100)
    credit_hours: int = Field(gt=0)
    department_id: Optional[int] = None
    description: Optional[str] = None


class CourseUpdate(BaseModel):
    course_code: Optional[str] = Field(
        default=None,
        min_length=2,
        max_length=30
    )

    course_name: Optional[str] = Field(
        default=None,
        min_length=2,
        max_length=100
    )

    credit_hours: Optional[int] = Field(default=None, gt=0)
    department_id: Optional[int] = None
    description: Optional[str] = None


class CourseResponse(BaseModel):
    id: int
    course_code: str
    course_name: str
    credit_hours: int
    department_id: Optional[int]
    description: Optional[str]

    model_config = ConfigDict(from_attributes=True)


# COURSE OFFERING

class CourseOfferingCreate(BaseModel):
    course_id: int
    teacher_id: int
    section_id: int
    academic_term_id: int

    classroom: Optional[str] = Field(
        default=None,
        max_length=50
    )

    schedule: Optional[dict] = None

    attendance_threshold: float = Field(
        default=75.00,
        ge=0,
        le=100
    )


class CourseOfferingUpdate(BaseModel):
    course_id: Optional[int] = None
    teacher_id: Optional[int] = None
    section_id: Optional[int] = None
    academic_term_id: Optional[int] = None

    classroom: Optional[str] = Field(
        default=None,
        max_length=50
    )

    schedule: Optional[dict] = None

    attendance_threshold: Optional[float] = Field(
        default=None,
        ge=0,
        le=100
    )


class CourseOfferingResponse(BaseModel):
    id: int
    course_id: int
    teacher_id: int
    section_id: int
    academic_term_id: int
    classroom: Optional[str]
    schedule: Optional[dict]
    attendance_threshold: float

    model_config = ConfigDict(from_attributes=True)


# ENROLLMENT

class EnrollmentCreate(BaseModel):
    student_id: int
    course_offering_id: int
    status: str = "active"


class EnrollmentUpdate(BaseModel):
    status: Optional[str] = None


class EnrollmentResponse(BaseModel):
    id: int
    student_id: int
    course_offering_id: int
    enrollment_date: Optional[date]
    status: Optional[str]

    model_config = ConfigDict(from_attributes=True)
