from sqlalchemy.orm import Session
from app.database import SessionLocal
from app.models.users import User
from app.utils.security import hash_password
from app.utils.identity import ADMIN_EMAIL

def create_admin():
    db: Session = SessionLocal()
    try:
        existing_admin = db.query(User).filter(
            User.role == "admin"
        ).first()

        if existing_admin:
            print("An administrator account already exists.")
            return

        existing_email = db.query(User).filter(
            User.email == ADMIN_EMAIL
        ).first()

        if existing_email:
            print("admin@ucp.edu.pk already exists.")
            return

        full_name = input(
            "Enter administrator full name: "
        ).strip()
        password = input(
            "Enter administrator password: "
        )

        admin_user = User(
            full_name=full_name,
            email=ADMIN_EMAIL,
            password_hash=hash_password(password),
            role="admin",
            is_active=True
        )

        db.add(admin_user)
        db.commit()
        print("Single administrator account created successfully.")

    except Exception as error:
        db.rollback()
        print("Error creating administrator:", error)

    finally:
        db.close()


if __name__ == "__main__":
    create_admin()