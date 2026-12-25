# facial recognition working standard
import cv2
import face_recognition
import numpy as np
from cryptography.fernet import Fernet
from app.config.settings import settings


def get_encryption_key():
    return settings.FACE_ENCRYPTION_KEY.encode()


def encrypt_embedding(embedding):
    cipher = Fernet(get_encryption_key())

    embedding_bytes = np.asarray(
        embedding,
        dtype=np.float64
    ).tobytes()

    encrypted = cipher.encrypt(embedding_bytes)

    return encrypted


def decrypt_embedding(encrypted_embedding):
    cipher = Fernet(get_encryption_key())

    decrypted = cipher.decrypt(encrypted_embedding)

    embedding = np.frombuffer(
        decrypted,
        dtype=np.float64
    )

    return embedding


def validate_frame(image_bytes):
    """
    Validate one webcam frame.
    """

    image_array = np.frombuffer(
        image_bytes,
        dtype=np.uint8
    )

    image = cv2.imdecode(
        image_array,
        cv2.IMREAD_COLOR
    )

    if image is None:
        raise ValueError("Invalid camera frame.")

    height, width = image.shape[:2]

    if width < 320 or height < 240:
        raise ValueError(
            "Camera resolution is too low."
        )

    rgb_image = cv2.cvtColor(
        image,
        cv2.COLOR_BGR2RGB
    )

    face_locations = face_recognition.face_locations(
        rgb_image,
        model="hog"
    )

    if len(face_locations) != 1:
        raise ValueError(
            "Exactly one face must be visible in the camera."
        )

    top, right, bottom, left = face_locations[0]

    face_width = right - left
    face_height = bottom - top

    if face_width < 80 or face_height < 80:
        raise ValueError(
            "Move closer to the camera."
        )

    gray_image = cv2.cvtColor(
        image,
        cv2.COLOR_BGR2GRAY
    )

    face_crop = gray_image[
        top:bottom,
        left:right
    ]

    blur_score = cv2.Laplacian(
        face_crop,
        cv2.CV_64F
    ).var()

    if blur_score < 50:
        raise ValueError(
            "Image is blurry. Keep your face still."
        )

    brightness = np.mean(face_crop)

    if brightness < 40 or brightness > 220:
        raise ValueError(
            "Lighting is unsuitable. Adjust your lighting."
        )

    encodings = face_recognition.face_encodings(
        rgb_image,
        known_face_locations=face_locations,
        num_jitters=1,
        model="small"
    )

    if len(encodings) != 1:
        raise ValueError(
            "Could not extract a face encoding."
        )

    return encodings[0]


def compare_embeddings(
    first_embedding,
    second_embedding,
    tolerance=0.45
):
    distance = np.linalg.norm(
        first_embedding - second_embedding
    )

    return distance <= tolerance



def get_face_turn_signal(image_bytes):
    """
    Calculate a facial landmark signal for head-turn detection.
    """

    image_array = np.frombuffer(
        image_bytes,
        dtype=np.uint8
    )

    image = cv2.imdecode(
        image_array,
        cv2.IMREAD_COLOR
    )

    if image is None:
        raise ValueError("Invalid camera frame.")

    rgb_image = cv2.cvtColor(
        image,
        cv2.COLOR_BGR2RGB
    )

    face_locations = face_recognition.face_locations(
        rgb_image,
        model="hog"
    )

    if len(face_locations) != 1:
        raise ValueError(
            "Exactly one face must be visible during verification."
        )

    landmarks_list = face_recognition.face_landmarks(
        rgb_image,
        face_locations=face_locations
    )

    if len(landmarks_list) != 1:
        raise ValueError(
            "Facial landmarks could not be detected."
        )

    landmarks = landmarks_list[0]

    if (
        "left_eye" not in landmarks
        or "right_eye" not in landmarks
        or "nose_tip" not in landmarks
    ):
        raise ValueError(
            "Could not detect the required facial landmarks."
        )

    left_eye = np.mean(
        landmarks["left_eye"],
        axis=0
    )

    right_eye = np.mean(
        landmarks["right_eye"],
        axis=0
    )

    nose = np.mean(
        landmarks["nose_tip"],
        axis=0
    )

    eye_distance = np.linalg.norm(
        right_eye - left_eye
    )

    if eye_distance < 1:
        raise ValueError(
            "Facial landmarks are too close together."
        )

    eye_center_x = (
        left_eye[0] + right_eye[0]
    ) / 2

    signal = (
        nose[0] - eye_center_x
    ) / eye_distance

    return float(signal)