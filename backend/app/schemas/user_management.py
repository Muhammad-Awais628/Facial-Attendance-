from typing import Optional

from pydantic import BaseModel, EmailStr, Field


class StudentCreate(BaseModel):
    full_name: str = Field(
        min_length=2,
        max_length=150
    )

    email: EmailStr

    password: str = Field(
        min_length=8,
        max_length=128
    )

    registration_number: str = Field(
        min_length=5,
        max_length=30
    )

    department_id: int
    program_id: int
    section_id: Optional[int] = None


class TeacherCreate(BaseModel):
    full_name: str = Field(
        min_length=2,
        max_length=150
    )

    email: EmailStr

    password: str = Field(
        min_length=8,
        max_length=128
    )

    employee_id: str = Field(
        min_length=2,
        max_length=30
    )

    department_id: int


class UserUpdate(BaseModel):
    full_name: str = Field(
        min_length=2,
        max_length=150
    )


class UserStatusUpdate(BaseModel):
    is_active: bool


class UserResponse(BaseModel):
    id: int
    full_name: str
    email: str
    role: str
    is_active: bool

    class Config:
        from_attributes = True


class UserListResponse(BaseModel):
    total: int
    users: list[UserResponse]