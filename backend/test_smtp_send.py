import smtplib
from email.message import EmailMessage

from app.config.settings import settings

message = EmailMessage()
message["Subject"] = "FaceAttend SMTP Test"
message["From"] = (
    f"{settings.SMTP_FROM_NAME} "
    f"<{settings.SMTP_FROM_EMAIL}>"
)
message["To"] = settings.SMTP_USERNAME
message.set_content(
    "This is a test email from FaceAttend.\n"
    "SMTP connection, authentication, and message delivery test."
)

try:
    with smtplib.SMTP(
        settings.SMTP_HOST,
        settings.SMTP_PORT,
        timeout=30
    ) as server:
        server.ehlo()
        server.starttls()
        server.ehlo()

        server.login(
            settings.SMTP_USERNAME,
            settings.SMTP_PASSWORD
        )

        print("SMTP login successful.")
        print("Sending test email...")

        result = server.send_message(message)

        print("Send result:", result)
        print("Test email sent successfully.")

except Exception as error:
    print("Email sending failed:", repr(error))