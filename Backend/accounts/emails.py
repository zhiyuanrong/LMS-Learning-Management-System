from urllib.parse import urlencode
from django.conf import settings
from django.core.mail import send_mail

from .tokens import generate_verification_token


def send_verification_email(user):
    query = urlencode({"token": generate_verification_token(user)})
    url = f"{settings.FRONTEND_URL.rstrip('/')}/verify-email?{query}"
    send_mail(
        subject="Verify your 999 HUB account",
        message=(
            "Welcome to 999 HUB! Confirm your email address here:\n\n"
            f"{url}\n\n"
            "This link expires in 24 hours. If you did not create this account, ignore this email."
        ),
        from_email=settings.DEFAULT_FROM_EMAIL,
        recipient_list=[user.email],
    )
