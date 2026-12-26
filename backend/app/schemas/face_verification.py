from pydantic import BaseModel


class VerificationChallengeResponse(BaseModel):
    challenge_id: str
    action: str
    instruction: str
    expires_in_seconds: int


class VerificationSessionResponse(BaseModel):
    session_id: int
    course_offering_id: int
    session_date: str
    start_time: str
    end_time: str
    status: str


class FaceVerificationResponse(BaseModel):
    success: bool
    verified: bool
    message: str
    student_id: int
    session_id: int
    distance: float | None
    threshold: float
    liveness_passed: bool
    attempt_id: int