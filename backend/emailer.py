"""Optional SMTP delivery for owner enquiry alerts."""
import asyncio
import os
import smtplib
import httpx
from email.message import EmailMessage
from email.utils import make_msgid

EMAIL_FROM_NAME = "Manaj Advanced Materials"

try:
    from backend.email_guard import _assert_safe_email
except ModuleNotFoundError:
    from email_guard import _assert_safe_email


def _deliver(to: list[str], subject: str, html: str) -> str:
    host = os.environ["SMTP_HOST"]
    sender = os.environ["EMAIL_FROM"]
    message = EmailMessage()
    message["From"] = sender
    message["To"] = ", ".join(to)
    message["Subject"] = subject
    message["Message-ID"] = make_msgid()
    message.set_content("A new enquiry has been received. View the details in the owner dashboard.")
    message.add_alternative(html, subtype="html")
    with smtplib.SMTP_SSL(host, int(os.environ.get("SMTP_PORT", "465")), timeout=30) as smtp:
        username = os.environ.get("SMTP_USERNAME")
        if username:
            smtp.login(username, os.environ["SMTP_PASSWORD"])
        smtp.send_message(message)
    return str(message["Message-ID"])


async def send_email(*, to: list[str], subject: str, html: str, idempotency_key: str | None = None) -> str:
    """Send an optional alert using the configured delivery adapter."""
    if os.environ.get("EMAIL_ENABLED", "false").lower() != "true":
        return ""
    _assert_safe_email(subject, html)
    provider = os.environ.get("EMAIL_PROVIDER", "smtp").lower()
    if provider == "resend":
        if not idempotency_key:
            raise ValueError("An idempotency key is required for delivery")
        async with httpx.AsyncClient(timeout=20) as client:
            response = await client.post(
                "https://api.resend.com/emails",
                headers={"Authorization": f"Bearer {os.environ['RESEND_API_KEY']}",
                         "Idempotency-Key": idempotency_key},
                json={"from": os.environ["EMAIL_FROM"], "to": to, "subject": subject, "html": html},
            )
            response.raise_for_status()
            return response.json()["id"]
    if provider != "smtp":
        raise ValueError("Unknown email provider")
    return await asyncio.to_thread(_deliver, to, subject, html)
