
import smtplib
from app.config.settings import settings

try:
    print("Connecting to Gmail SMTP...")

    with smtplib.SMTP(
        settings.SMTP_HOST,
        settings.SMTP_PORT,
        timeout=30
    ) as server:

        server.set_debuglevel(1)

        print("Sending EHLO...")
        server.ehlo()

        print("Starting TLS...")
        server.starttls()

        print("Sending EHLO after TLS...")
        server.ehlo()

        print("Logging into Gmail...")
        server.login(
            settings.SMTP_USERNAME,
            settings.SMTP_PASSWORD
        )

        print("SMTP LOGIN SUCCESSFUL!")

except Exception as error:
    print("SMTP ERROR:", repr(error))
