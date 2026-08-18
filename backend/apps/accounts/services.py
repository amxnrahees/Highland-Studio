from .emails import send_verification_email
from .models import User


def register_user(**validated_data) -> User:
    user = User.objects.create_user(**validated_data)

    send_verification_email(user)

    return user
