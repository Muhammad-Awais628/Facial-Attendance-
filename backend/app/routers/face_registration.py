import hashlib
import secrets

from datetime import datetime, timedelta, timezone
from pathlib import Path

import numpy as np

from fastapi import (
    APIRouter,
    Depends,
    HTTPException,
    UploadFile,
    File,
    Form
)

from sqlalchemy.orm import Session

from app.dependencies.database import get_db
from app.dependencies.auth import get_current_user

from app.models.users import User, Student

from app.models.faces import (
    FaceProfile,
    FaceSample,
    FaceEmbedding,
    FaceLivenessChallenge
)

from app.models.system import ConsentRecord

from app.schemas.face_registration import (
    FaceStatusResponse,
    FaceRegistrationResponse,
    FaceWithdrawalResponse,
    FaceChallengeResponse
)

from app.services.face_registration_service import (
    validate_frame,
    encrypt_embedding,
    decrypt_embedding,
    get_face_turn_signal
)

from app.config.settings import settings


router = APIRouter(
    prefix="/api/student/face",
    tags=["Student Face Enrollment"]
)


CHALLENGE_DURATION_SECONDS = 120

MINIMUM_FRAMES = 12
MAXIMUM_FRAMES = 30

TURN_THRESHOLD = 0.12
RETURN_THRESHOLD = 0.08


def require_student(db: Session, current_user: User):

    if current_user.role != "student":
        raise HTTPException(
            status_code=403,
            detail="Only students can register their face."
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


def get_face_profile(db: Session, student_id: int):

    return db.query(FaceProfile).filter(
        FaceProfile.student_id == student_id
    ).first()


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


@router.get("/consent")
def get_consent(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):

    student = require_student(db, current_user)

    return {
        "consent_given": has_current_consent(
            db,
            student.id
        ),
        "consent_version": settings.FACE_CONSENT_VERSION
    }


@router.post("/consent")
def give_consent(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):

    student = require_student(db, current_user)

    if has_current_consent(db, student.id):
        return {
            "success": True,
            "message": "Biometric consent has already been recorded."
        }

    consent = ConsentRecord(
        student_id=student.id,
        consent_given=True,
        consent_version=settings.FACE_CONSENT_VERSION
    )

    db.add(consent)
    db.commit()

    return {
        "success": True,
        "message": "Biometric consent recorded."
    }


@router.get(
    "/status",
    response_model=FaceStatusResponse
)
def face_status(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):

    student = require_student(db, current_user)

    profile = get_face_profile(
        db,
        student.id
    )

    if not profile:

        return FaceStatusResponse(
            registered=False,
            status="not_registered",
            sample_count=0,
            consent_given=has_current_consent(
                db,
                student.id
            )
        )

    sample_count = db.query(FaceSample).filter(
        FaceSample.face_profile_id == profile.id
    ).count()

    return FaceStatusResponse(
        registered=(
            profile.registration_status == "verified"
        ),
        status=profile.registration_status,
        sample_count=sample_count,
        consent_given=has_current_consent(
            db,
            student.id
        )
    )


@router.post(
    "/challenge",
    response_model=FaceChallengeResponse
)
def create_liveness_challenge(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):

    student = require_student(
        db,
        current_user
    )

    if not has_current_consent(
        db,
        student.id
    ):
        raise HTTPException(
            status_code=403,
            detail="Biometric consent is required."
        )

        new_face = np.mean(accepted_embeddings, axis=0)
        others = db.query(FaceEmbedding).join(
            FaceProfile, FaceProfile.id == FaceEmbedding.face_profile_id
        ).filter(
            FaceProfile.student_id != student.id,
            FaceEmbedding.is_active.is_(True)
        ).all()
        for other in others:
            known = decrypt_embedding(other.embedding_data)
            if np.linalg.norm(new_face - known) <= 0.45:
                raise HTTPException(
                    status_code=409,
                    detail="This face matches another account. Contact administration."
                )

        profile = get_face_profile(
            db,
            student.id
        )

        if (
            profile
            and profile.registration_status in ("verified", "disabled")
        ):
            raise HTTPException(
            status_code=409,
            detail="Face is already registered."
        )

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

    return FaceChallengeResponse(
        challenge_id=challenge_id,
        action="turn_and_return",
        instruction=(
            "Look straight at the camera, "
            "turn your head slightly to either side, "
            "then return to the original position."
        ),
        expires_in_seconds=CHALLENGE_DURATION_SECONDS
    )


def verify_liveness_sequence(
    signals: list[float]
):

    if len(signals) < MINIMUM_FRAMES:
        raise ValueError(
            "Not enough frames for liveness verification."
        )

    baseline = float(
        np.mean(signals[:3])
    )

    final_position = float(
        np.mean(signals[-3:])
    )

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
            "Head movement was not detected. "
            "Turn your head slightly and try again."
        )

    if final_difference > RETURN_THRESHOLD:
        raise ValueError(
            "Return your head to the original position."
        )


@router.post(
    "/register",
    response_model=FaceRegistrationResponse
)
async def register_face(
    challenge_id: str = Form(...),
    frames: list[UploadFile] = File(...),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):

    student = require_student(
        db,
        current_user
    )

    if not has_current_consent(
        db,
        student.id
    ):
        raise HTTPException(
            status_code=403,
            detail="Biometric consent is required."
        )

    if not MINIMUM_FRAMES <= len(frames) <= MAXIMUM_FRAMES:
        raise HTTPException(
            status_code=400,
            detail=(
                f"Submit between {MINIMUM_FRAMES} "
                f"and {MAXIMUM_FRAMES} camera frames."
            )
        )

    # Lock the challenge row to prevent concurrent reuse.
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
            detail="Liveness challenge expired. Start again."
        )

    if challenge.action != "turn_and_return":
        raise HTTPException(
            status_code=400,
            detail="Unsupported liveness challenge."
        )

    # Consume challenge before processing frames.
    # Even failed submissions cannot replay this challenge.
    challenge.used_at = now
    db.commit()

    accepted_frames = []
    accepted_embeddings = []
    accepted_hashes = set()
    signals = []

    try:

        for frame in frames:

            if frame.content_type not in (
                "image/jpeg",
                "image/png"
            ):
                raise HTTPException(
                    status_code=400,
                    detail="Only JPEG and PNG camera frames are accepted."
                )

            image_bytes = await frame.read()

            if not image_bytes:
                raise HTTPException(
                    status_code=400,
                    detail="An empty camera frame was submitted."
                )

            if len(image_bytes) > 5 * 1024 * 1024:
                raise HTTPException(
                    status_code=400,
                    detail="A camera frame is too large."
                )

            image_hash = hashlib.sha256(
                image_bytes
            ).hexdigest()

            if image_hash in accepted_hashes:
                raise HTTPException(
                    status_code=400,
                    detail="Duplicate camera frames detected."
                )

            accepted_hashes.add(image_hash)

            try:

                embedding = validate_frame(
                    image_bytes
                )

                signal = get_face_turn_signal(
                    image_bytes
                )

            except ValueError as error:

                raise HTTPException(
                    status_code=400,
                    detail=str(error)
                )

            accepted_frames.append(
                (image_bytes, image_hash)
            )

            accepted_embeddings.append(
                embedding
            )

            signals.append(signal)

        try:
            verify_liveness_sequence(signals)

        except ValueError as error:

            raise HTTPException(
                status_code=400,
                detail=str(error)
            )

        # Verify that the frames belong to the same person.
        first_embedding = accepted_embeddings[0]

        for embedding in accepted_embeddings[1:]:

            distance = np.linalg.norm(
                first_embedding - embedding
            )

            if distance > 0.45:
                raise HTTPException(
                    status_code=400,
                    detail=(
                        "The submitted frames do not appear "
                        "to belong to the same person."
                    )
                )

        profile = get_face_profile(
            db,
            student.id
        )

        if (
            profile
            and profile.registration_status in ("verified", "disabled")
        ):
            raise HTTPException(
                status_code=409,
                detail="Face is already registered."
            )

        if not profile:

            profile = FaceProfile(
                student_id=student.id,
                registration_status="pending"
            )

            db.add(profile)
            db.flush()

        # Select three frames closest to the original head position.
        baseline = float(
            np.mean(signals[:3])
        )

        candidate_indices = sorted(
            range(len(signals)),
            key=lambda index: abs(
                signals[index] - baseline
            )
        )

        selected_indices = sorted(
            candidate_indices[:3]
        )

        storage_dir = (
            Path(settings.FACE_STORAGE_DIR)
            / str(student.id)
        )

        storage_dir.mkdir(
            parents=True,
            exist_ok=True
        )

        saved_paths = []

        try:

            selected_embeddings = []

            for index, frame_index in enumerate(
                selected_indices
            ):

                image_bytes, image_hash = (
                    accepted_frames[frame_index]
                )

                image_path = storage_dir / (
                    f"sample_{secrets.token_hex(12)}.jpg"
                )

                image_path.write_bytes(
                    image_bytes
                )

                saved_paths.append(image_path)

                sample = FaceSample(
                    face_profile_id=profile.id,
                    image_path=str(image_path),
                    image_hash=image_hash,
                    processing_status="processed"
                )

                db.add(sample)
                db.flush()

                selected_embeddings.append(
                    accepted_embeddings[frame_index]
                )

                if index == 0:
                    representative_sample_id = sample.id

            # One representative embedding, not three active embeddings.
            representative_embedding = np.mean(
                selected_embeddings,
                axis=0
            )

            encrypted_embedding = encrypt_embedding(
                representative_embedding
            )

            # Disable any previous active embedding before adding a new one.
            db.query(FaceEmbedding).filter(
                FaceEmbedding.face_profile_id == profile.id,
                FaceEmbedding.is_active.is_(True)
            ).update(
                {"is_active": False},
                synchronize_session=False
            )

            face_embedding = FaceEmbedding(
                face_profile_id=profile.id,
                face_sample_id=representative_sample_id,
                embedding_data=encrypted_embedding,
                model_name=settings.FACE_MODEL_NAME,
                model_version=settings.FACE_MODEL_VERSION,
                is_active=True
            )

            db.add(face_embedding)

            profile.registration_status = "verified"
            profile.registered_at = datetime.utcnow()
            profile.last_updated_at = datetime.utcnow()

            db.commit()

        except Exception:
            db.rollback()

            for path in saved_paths:
                if path.exists():
                    path.unlink()

            raise

        return FaceRegistrationResponse(
            success=True,
            message="Live camera face enrollment completed.",
            sample_count=3,
            status="verified"
        )

    except HTTPException:
        raise

    except Exception:
        db.rollback()
        raise HTTPException(
            status_code=500,
            detail="An unexpected error occurred during enrollment."
        )


@router.post(
    "/withdraw",
    response_model=FaceWithdrawalResponse
)
def withdraw_face(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):

    student = require_student(
        db,
        current_user
    )

    profile = get_face_profile(
        db,
        student.id
    )

    if not profile:
        raise HTTPException(
            status_code=404,
            detail="Face profile not found."
        )

    for sample in db.query(FaceSample).filter(
        FaceSample.face_profile_id == profile.id
    ).all():
        Path(sample.image_path).unlink(missing_ok=True)
    profile.registration_status = "disabled"
    profile.last_updated_at = datetime.utcnow()

    db.query(FaceEmbedding).filter(
        FaceEmbedding.face_profile_id == profile.id
    ).update(
        {"is_active": False},
        synchronize_session=False
    )

    db.commit()

    return FaceWithdrawalResponse(
        success=True,
        message=(
            "Face enrollment disabled. "
            "Contact administration if you need to re-enroll."
        )
    )