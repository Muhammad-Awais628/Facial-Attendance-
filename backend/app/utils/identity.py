import re


ADMIN_EMAIL = "admin@ucp.edu.pk"

STUDENT_EMAIL_PATTERN = (
    r"^l1[fs]\d{2}[a-z]{4}\d+@ucp\.edu\.pk$"
)

TEACHER_EMAIL_PATTERN = (
    r"^[a-z]+(?:\.[a-z]+)?@ucp\.edu\.pk$"
)


def normalize_email(email: str) -> str:
    return email.strip().lower()


def is_student_email(email: str) -> bool:
    email = normalize_email(email)

    return bool(
        re.fullmatch(STUDENT_EMAIL_PATTERN, email)
    )


def is_teacher_email(email: str) -> bool:
    email = normalize_email(email)

    return bool(
        re.fullmatch(TEACHER_EMAIL_PATTERN, email)
    )


def is_admin_email(email: str) -> bool:
    email = normalize_email(email)

    return email == ADMIN_EMAIL