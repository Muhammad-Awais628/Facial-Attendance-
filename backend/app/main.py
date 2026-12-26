from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.exc import SQLAlchemyError
from app.config.settings import settings
from app.routers import system_router
from app.routers import auth
from app.routers import role_test
from app.utils.exceptions import database_exception_handler
from app.routers import user_management
# Importing models registers all 26 tables.
from app import models
from app.routers import academics
from contextlib import asynccontextmanager
from app.routers import face_registration
from app.routers import face_verification
from app.routers import student_attendance
from app.routers import attendance
from app.routers import reports


@asynccontextmanager
async def lifespan(app: FastAPI):
    start_scheduler()

    yield

    stop_scheduler()

app = FastAPI(
    title=settings.APP_NAME,
    version=settings.APP_VERSION,
    debug=settings.DEBUG,
    lifespan=lifespan
)

# Frontend connection
app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5173",
        "http://127.0.0.1:5173"
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"]
)

# Database exception handling
app.add_exception_handler(
    SQLAlchemyError,
    database_exception_handler
)

# System routes (Phase 2)
app.include_router(
    system_router,
    prefix=settings.API_PREFIX
)

# Authentication routes
app.include_router(
    auth.router
    # prefix=settings.API_PREFIX
)

# Role testing routes
app.include_router(
    role_test.router,
    # prefix=settings.API_PREFIX
)

# Root endpoint
@app.get("/")
def root():
    return {
        "success": True,
        "message": "Welcome to FaceAttend API"
    }

# Health check endpoint
@app.get("/api/health")
def health_check():
    return {
        "success": True,
        "message": "FaceAttend API is running"
    }

app.include_router(user_management.router)
app.include_router(academics.router)


from contextlib import asynccontextmanager

from app.services.scheduler_runner import (
    start_scheduler,
    stop_scheduler
)

from app.routers import timetable
app.include_router(timetable.router)

app.include_router(face_registration.router)
app.include_router(face_verification.router)
app.include_router(student_attendance.router)
app.include_router(attendance.router)
app.include_router(reports.router)