from pydantic import BaseModel, EmailStr, Field
from typing import Literal

class LoginRequest(BaseModel):
    role: Literal["student", "teacher", "admin"]
    email: EmailStr = Field(
        min_length=5,
        max_length=255
    )

    password: str = Field(
        min_length=1,
        max_length=128
    )

class UserResponse(BaseModel):
    id: int
    full_name: str
    email: EmailStr
    role: str
    is_active: bool

class LoginResponse(BaseModel):
    access_token: str
    token_type: str
    user: UserResponse