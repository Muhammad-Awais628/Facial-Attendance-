from app.models.base import Base

from app.models.users import (
    User,
    Student,
    Teacher,
)

from app.models.academics import (
    Department,
    AcademicTerm,
    Program,
    ClassSection,
    Course,
    CourseOffering,
    Enrollment,
)

from app.models.faces import (
    FaceProfile,
    FaceSample,
    FaceEmbedding,
    FaceVerificationAttempt,
    FaceEvaluationResult,
)

from app.models.attendance import (
    AttendanceDevice,
    ClassTimetable,
    ClassScheduleException,
    AttendanceSession,
    AttendanceRecord,
    ManualAttendanceLog,
)

from app.models.system import (
    ConsentRecord,
    AuditLog,
    RefreshToken,
    Notification,
    EmailAlertLog,
)


__all__ = [
    "Base",
    "User",
    "Student",
    "Teacher",
    "Department",
    "AcademicTerm",
    "Program",
    "ClassSection",
    "Course",
    "CourseOffering",
    "Enrollment",
    "FaceProfile",
    "FaceSample",
    "FaceEmbedding",
    "FaceVerificationAttempt",
    "FaceEvaluationResult",
    "AttendanceDevice",
    "ClassTimetable",
    "ClassScheduleException",
    "AttendanceSession",
    "AttendanceRecord",
    "ManualAttendanceLog",
    "ConsentRecord",
    "AuditLog",
    "RefreshToken",
    "Notification",
    "EmailAlertLog",
]

from app.models.faces import (
    FaceProfile,
    FaceSample,
    FaceEmbedding
)

from app.models.system import ConsentRecord