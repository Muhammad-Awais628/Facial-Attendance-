import time
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.dependencies.database import get_db
from app.dependencies.auth import get_current_user

from app.models.users import User

from app.schemas.auth import LoginRequest, LoginResponse, UserResponse

from app.utils.security import verify_password, create_access_token

from app.utils.identity import (
    normalize_email,
    is_student_email,
    is_teacher_email,
    is_admin_email
)

router = APIRouter(
    prefix="/api/auth",
    tags=["Authentication"]
)

def validate_account_identity(user: User):
    email = normalize_email(user.email)
    if user.role == "student":
        if not is_student_email(email):
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Invalid student institutional email"
            )

    elif user.role == "teacher":
        if not is_teacher_email(email):
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Invalid teacher institutional email"
            )

    elif user.role == "admin":
        if not is_admin_email(email):
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Invalid administrator email"
            )

    else:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Invalid account role"
        )
# 5 wrong passwords lock that email for 15 minutes (reset on restart).
failed_logins: dict[str, list[float]] = {}

@router.post("/login", response_model=LoginResponse)
def login(
    request: LoginRequest,
    db: Session = Depends(get_db)
):
    email = normalize_email(request.email)
    recent = [t for t in failed_logins.get(email, []) if time.time() - t < 900]
    failed_logins[email] = recent
    if len(recent) >= 5:
        raise HTTPException(
            status_code=429,
            detail="Too many attempts. Try again in 15 minutes."
        )
    user = db.query(User).filter(
        User.email == email
    ).first()

    if user is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid email or password"
        )

    if not user.is_active:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Your account is inactive"
        )

    validate_account_identity(user)

    if not verify_password(
        request.password,
        user.password_hash
    ):
        failed_logins[email].append(time.time())
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid email or password"
        )
    
    if request.role != user.role:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="This account cannot sign in here. Select the correct tab."
        )

    failed_logins.pop(email, None)

    access_token = create_access_token(
        user_id=user.id,
        user_role=user.role,
        version=user.token_version
    )

    return {
        "access_token": access_token,
        "token_type": "bearer",
        "user": {
            "id": user.id,
            "full_name": user.full_name,
            "email": user.email,
            "role": user.role,
            "is_active": user.is_active
        }
    }

@router.get("/me", response_model=UserResponse)
def get_my_profile(
    current_user: User = Depends(get_current_user)
):

    validate_account_identity(current_user)
    return {
        "id": current_user.id,
        "full_name": current_user.full_name,
        "email": current_user.email,
        "role": current_user.role,
        "is_active": current_user.is_active
    }


@router.post("/logout")
def logout(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    current_user.token_version += 1
    db.commit()
    return {
        "success": True,
        "message": "Logout successful. Remove the token from the client."
    }

