from django.conf import settings
from django.core.mail import send_mail

from .models import User
from .tokens import create_email_verification_token, create_password_reset_token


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


def send_reset_password_email(user: User) -> None:
    token = create_password_reset_token(user.pk)
    reset_password_url = f"{settings.FRONTEND_URL}/reset-password?token={token}"
    send_mail(
        subject="Reset your password",
        message=(
            f"Use the following link to reset your password:\n\n{reset_password_url}"
        ),
        from_email=settings.DEFAULT_FROM_EMAIL,
        recipient_list=[user.email],
    )
