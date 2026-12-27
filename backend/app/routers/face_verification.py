import secrets
import numpy as np

from datetime import datetime, timedelta, timezone
from fastapi import APIRouter, Depends, HTTPException, UploadFile, File, Form
from sqlalchemy.orm import Session

from app.dependencies.database import get_db
from app.dependencies.auth import get_current_user

from app.models.users import User, Student
from app.models.faces import (
    FaceProfile,
    FaceEmbedding,
    FaceLivenessChallenge,
    FaceVerificationAttempt
)
from app.models.attendance import AttendanceSession
from app.models.academics import Enrollment
from app.models.system import ConsentRecord

from app.config.settings import settings

from app.services.face_registration_service import (
    validate_frame,
    decrypt_embedding,
    get_face_turn_signal
)

from app.schemas.face_verification import (
    VerificationChallengeResponse,
    VerificationSessionResponse,
    FaceVerificationResponse
)


router = APIRouter(
    prefix="/api/student/face-verification",
    tags=["Student Face Verification"]
)


CHALLENGE_DURATION_SECONDS = 120
MINIMUM_FRAMES = 12
MAXIMUM_FRAMES = 30

MATCH_THRESHOLD = 0.45
TURN_THRESHOLD = 0.12
RETURN_THRESHOLD = 0.08


def require_student(db: Session, current_user: User):

    if current_user.role != "student":
        raise HTTPException(
            status_code=403,
            detail="Only students can verify their face."
        )

    if not current_user.is_active:
        raise HTTPException(
            status_code=403,
            detail="Account is inactive."
        )

    student = db.query(Student).filter(
        Student.user_id == current_user.id
    ).first()

    if not student:
        raise HTTPException(
            status_code=404,
            detail="Student profile not found."
        )

    if student.enrollment_status != "active":
        raise HTTPException(
            status_code=403,
            detail="Student enrollment is inactive."
        )

    return student


def has_current_consent(db: Session, student_id: int):

    consent = db.query(ConsentRecord).filter(
        ConsentRecord.student_id == student_id,
        ConsentRecord.consent_given.is_(True),
        ConsentRecord.consent_version == settings.FACE_CONSENT_VERSION,
        ConsentRecord.withdrawn_at.is_(None)
    ).order_by(
        ConsentRecord.given_at.desc()
    ).first()

    return consent is not None


def get_verified_profile(db: Session, student_id: int):

    profile = db.query(FaceProfile).filter(
        FaceProfile.student_id == student_id,
        FaceProfile.registration_status == "verified"
    ).first()

    if not profile:
        raise HTTPException(
            status_code=403,
            detail="Complete face enrollment before verification."
        )

    embedding = db.query(FaceEmbedding).filter(
        FaceEmbedding.face_profile_id == profile.id,
        FaceEmbedding.is_active.is_(True)
    ).first()

    if not embedding:
        raise HTTPException(
            status_code=404,
            detail="Active face embedding was not found."
        )

    return profile, embedding


def require_active_enrolled_session(
    db: Session,
    student_id: int,
    session_id: int
):

    session = db.query(AttendanceSession).filter(
        AttendanceSession.id == session_id,
        AttendanceSession.status == "active"
    ).first()

    if not session:
        raise HTTPException(
            status_code=404,
            detail="Attendance session is not currently active."
        )

    enrollment = db.query(Enrollment).filter(
        Enrollment.student_id == student_id,
        Enrollment.course_offering_id == session.course_offering_id,
        Enrollment.status == "active"
    ).first()

    if not enrollment:
        raise HTTPException(
            status_code=403,
            detail="You are not enrolled in this course session."
        )

    return session


def verify_liveness_sequence(signals: list[float]):

    if len(signals) < MINIMUM_FRAMES:
        raise ValueError(
            "Not enough frames for liveness verification."
        )

    baseline = float(np.mean(signals[:3]))
    final_position = float(np.mean(signals[-3:]))

    middle_signals = signals[3:-3]

    maximum_movement = max(
        abs(value - baseline)
        for value in middle_signals
    )

    final_difference = abs(
        final_position - baseline
    )

    if maximum_movement < TURN_THRESHOLD:
        raise ValueError(
            "Head movement was not detected. Turn your head and retry."
        )

    if final_difference > RETURN_THRESHOLD:
        raise ValueError(
            "Return your head to its original position."
        )


@router.get(
    "/sessions",
    response_model=list[VerificationSessionResponse]
)
def get_active_sessions(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):

    student = require_student(db, current_user)

    sessions = db.query(
        AttendanceSession
    ).join(
        Enrollment,
        Enrollment.course_offering_id
        == AttendanceSession.course_offering_id
    ).filter(
        Enrollment.student_id == student.id,
        Enrollment.status == "active",
        AttendanceSession.status == "active"
    ).order_by(
        AttendanceSession.start_time
    ).all()

    return [
        VerificationSessionResponse(
            session_id=session.id,
            course_offering_id=session.course_offering_id,
            session_date=session.session_date.isoformat(),
            start_time=session.start_time.isoformat(),
            end_time=session.end_time.isoformat()
            if session.end_time else "",
            status=session.status
        )
        for session in sessions
    ]


@router.post(
    "/challenge",
    response_model=VerificationChallengeResponse
)
def create_verification_challenge(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):

    student = require_student(db, current_user)

    if not has_current_consent(db, student.id):
        raise HTTPException(
            status_code=403,
            detail="Biometric consent is required."
        )

    get_verified_profile(db, student.id)

    challenge_id = secrets.token_urlsafe(32)

    now = datetime.now(timezone.utc)

    challenge = FaceLivenessChallenge(
        id=challenge_id,
        student_id=student.id,
        action="turn_and_return",
        expires_at=now + timedelta(
            seconds=CHALLENGE_DURATION_SECONDS
        )
    )

    db.add(challenge)
    db.commit()

    return VerificationChallengeResponse(
        challenge_id=challenge_id,
        action="turn_and_return",
        instruction=(
            "Look directly at the camera, turn your head slightly "
            "to one side, then return to your original position."
        ),
        expires_in_seconds=CHALLENGE_DURATION_SECONDS
    )


@router.post(
    "/verify/{session_id}",
    response_model=FaceVerificationResponse
)
async def verify_face(
    session_id: int,
    challenge_id: str = Form(...),
    frames: list[UploadFile] = File(...),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):

    student = require_student(db, current_user)

    if not has_current_consent(db, student.id):
        raise HTTPException(
            status_code=403,
            detail="Biometric consent is required."
        )

    profile, registered_embedding = get_verified_profile(
        db,
        student.id
    )

    session = require_active_enrolled_session(
        db,
        student.id,
        session_id
    )

    if not MINIMUM_FRAMES <= len(frames) <= MAXIMUM_FRAMES:
        raise HTTPException(
            status_code=400,
            detail=f"Submit between {MINIMUM_FRAMES} and "
                   f"{MAXIMUM_FRAMES} camera frames."
        )

    challenge = db.query(
        FaceLivenessChallenge
    ).filter(
        FaceLivenessChallenge.id == challenge_id,
        FaceLivenessChallenge.student_id == student.id
    ).with_for_update().first()

    if not challenge:
        raise HTTPException(
            status_code=400,
            detail="Invalid liveness challenge."
        )

    now = datetime.now(timezone.utc)

    if challenge.used_at is not None:
        raise HTTPException(
            status_code=400,
            detail="This challenge has already been used."
        )

    if challenge.expires_at <= now:
        challenge.used_at = now
        db.commit()

        raise HTTPException(
            status_code=400,
            detail="Challenge expired. Start a new challenge."
        )

    if challenge.action != "turn_and_return":
        raise HTTPException(
            status_code=400,
            detail="Unsupported challenge."
        )

    # A challenge can be used only once.
    challenge.used_at = now
    db.commit()

    embeddings = []
    signals = []
    accepted_hashes = set()

    import hashlib

    try:

        for frame in frames:

            if frame.content_type not in (
                "image/jpeg",
                "image/png"
            ):
                raise HTTPException(
                    status_code=400,
                    detail="Only webcam JPEG and PNG frames are accepted."
                )

            image_bytes = await frame.read()

            if not image_bytes:
                raise HTTPException(
                    status_code=400,
                    detail="An empty webcam frame was submitted."
                )

            if len(image_bytes) > 5 * 1024 * 1024:
                raise HTTPException(
                    status_code=400,
                    detail="A webcam frame exceeds the 5 MB limit."
                )

            image_hash = hashlib.sha256(
                image_bytes
            ).hexdigest()

            if image_hash in accepted_hashes:
                raise HTTPException(
                    status_code=400,
                    detail="Duplicate webcam frames detected."
                )

            accepted_hashes.add(image_hash)

            try:
                live_embedding = validate_frame(image_bytes)
                signal = get_face_turn_signal(image_bytes)

            except ValueError as error:
                raise HTTPException(
                    status_code=400,
                    detail=str(error)
                )

            embeddings.append(live_embedding)
            signals.append(signal)

        try:
            verify_liveness_sequence(signals)

        except ValueError as error:
            raise HTTPException(
                status_code=400,
                detail=str(error)
            )

        # Use the mean embedding from the live webcam sequence.
        live_embedding = np.mean(
            embeddings,
            axis=0
        )

        # Registered embedding is encrypted in PostgreSQL.
        known_embedding = decrypt_embedding(
            registered_embedding.embedding_data
        )

        distance = float(
            np.linalg.norm(
                live_embedding - known_embedding
            )
        )

        verified = distance <= MATCH_THRESHOLD

        result = "matched" if verified else "no_match"

        attempt = FaceVerificationAttempt(
            student_id=student.id,
            face_profile_id=profile.id,
            attendance_session_id=session.id,
            device_id=session.device_id,
            similarity_score=min(distance, 1.0),
            is_match=verified,
            liveness_passed=True,
            result=result
        )

        db.add(attempt)
        db.commit()
        db.refresh(attempt)

        if verified:
            message = "Face verification successful."
        else:
            message = (
                "Face verification failed. "
                "Please try again or contact your teacher."
            )

        return FaceVerificationResponse(
            success=True,
            verified=verified,
            message=message,
            student_id=student.id,
            session_id=session.id,
            distance=round(distance, 5),
            threshold=MATCH_THRESHOLD,
            liveness_passed=True,
            attempt_id=attempt.id
        )

    except HTTPException:
        raise

    except Exception:
        db.rollback()

        raise HTTPException(
            status_code=500,
            detail="Unexpected error during face verification."
        )