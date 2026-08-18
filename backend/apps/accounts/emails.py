from django.conf import settings
from django.core.mail import send_mail

from .models import User
from .tokens import create_email_verification_token


def send_verification_email(user: User) -> None:
    token = create_email_verification_token(user.pk)
    verification_url = f"{settings.FRONTEND_URL}/verify-email?token={token}"
    send_mail(
        subject="Verify your email",
        message=(
            f"Please verify your email address by visiting:\n\n{verification_url}"
        ),
        from_email=settings.DEFAULT_FROM_EMAIL,
        recipient_list=[user.email],
    )
