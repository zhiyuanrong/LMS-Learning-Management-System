from urllib.parse import urlencode
from django.conf import settings
from django.core.mail import EmailMessage, send_mail
from django.contrib.auth.tokens import default_token_generator

from .tokens import generate_verification_token


def send_verification_email(user):
    query = urlencode({"token": generate_verification_token(user)})
    url = f"{settings.FRONTEND_URL.rstrip('/')}/verify-email?{query}"
    message = EmailMessage(
        subject="Verify your 999 HUB account",
        body=(
            "Welcome to 999 HUB! Confirm your email address here:\n\n"
            f"{url}\n\n"
            "This link expires in 24 hours. If you did not create this account, ignore this email."
        ),
        from_email=settings.DEFAULT_FROM_EMAIL,
        to=[user.email],
    )
    if settings.RESEND_VERIFY_TEMPLATE_ID:
        message.resend_template = {
            "id": settings.RESEND_VERIFY_TEMPLATE_ID,
            "variables": {"VERIFY_URL": url},
        }
    if message.send() != 1:
        raise RuntimeError("Verification email was not sent")


def send_password_reset_email(user):
    query = urlencode({"uid": user.pk, "token": default_token_generator.make_token(user)})
    url = f"{settings.FRONTEND_URL.rstrip('/')}/reset-password?{query}"
    count = send_mail(
        subject="Reset your 999 HUB password",
        message=(
            "You requested a password reset for 999 HUB. Open this link to choose a new password:\n\n"
            f"{url}\n\n"
            "This link expires in 30 minutes and can only be used once. "
            "If you did not request a reset, ignore this email."
        ),
        from_email=settings.DEFAULT_FROM_EMAIL,
        recipient_list=[user.email],
    )
    if count != 1:
        raise RuntimeError("Password reset email was not sent")


def send_email_change_email(email, token):
    query = urlencode({"token": token})
    url = f"{settings.FRONTEND_URL.rstrip('/')}/confirm-email-change?{query}"
    count = send_mail(
        subject="Confirm your new 999 HUB email",
        message=(
            "You requested to change your 999 HUB email address. Confirm the new address:\n\n"
            f"{url}\n\n"
            "This link expires in 30 minutes and can only be used once. "
            "If you did not request this change, ignore this email."
        ),
        from_email=settings.DEFAULT_FROM_EMAIL,
        recipient_list=[email],
    )
    if count != 1:
        raise RuntimeError("Email change confirmation was not sent")
