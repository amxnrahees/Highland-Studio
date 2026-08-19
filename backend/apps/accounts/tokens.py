from django.conf import settings
from django.core import signing
from rest_framework_simplejwt.tokens import RefreshToken

from .models import User

EMAIL_VERIFICATION_SALT = "accounts.email-verification"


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
