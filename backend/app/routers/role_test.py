from fastapi import APIRouter, Depends
from app.dependencies.auth import require_role

router = APIRouter(
    prefix="/api/dashboard",
    tags=["Role Access"]
)

@router.get("/student")
def student_dashboard(
    user=Depends(require_role("student"))
):
    return {
        "success": True,
        "message": "Student dashboard access granted",
        "role": user.role
    }

@router.get("/teacher")
def teacher_dashboard(
    user=Depends(require_role("teacher"))
):
    return {
        "success": True,
        "message": "Teacher dashboard access granted",
        "role": user.role
    }

@router.get("/admin")
def admin_dashboard(
    user=Depends(require_role("admin"))
):
    return {
        "success": True,
        "message": "Administrator dashboard access granted",
        "role": user.role
    }