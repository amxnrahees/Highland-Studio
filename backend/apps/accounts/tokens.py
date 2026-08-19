from django.conf import settings
from django.core import signing
from rest_framework_simplejwt.tokens import RefreshToken

from common.constants.accounts import EMAIL_VERIFICATION_SALT, PASSWORD_RESET_SALT

from .models import User


def create_token_pair(user: User) -> tuple[str, str]:
    refresh = RefreshToken.for_user(user)
    return (
        str(refresh.access_token),
        str(refresh),
    )


def create_email_verification_token(user_id: int) -> str:
    return signing.dumps(
        {"user_id": str(user_id)},
        salt=EMAIL_VERIFICATION_SALT,
    )


def verify_email_verification_token(
    token: str,
) -> str:
    data = signing.loads(
        token,
        salt=EMAIL_VERIFICATION_SALT,
        max_age=settings.EMAIL_VERIFICATION_TOKEN_MAX_AGE,
    )
    return data["user_id"]


def create_password_reset_token(user) -> str:
    return signing.dumps(
        {
            "user_id": str(user.id),
            "password": user.password,
        },
        salt=PASSWORD_RESET_SALT,
    )


def verify_password_reset_token(token: str) -> dict:
    return signing.loads(
        token,
        salt=PASSWORD_RESET_SALT,
        max_age=settings.PASSWORD_RESET_TOKEN_MAX_AGE,
    )
