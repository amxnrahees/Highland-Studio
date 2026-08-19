import uuid

import pytest
from django.core import mail
from django.test import override_settings
from django.urls import reverse
from rest_framework import status

from apps.accounts.models import User
from apps.accounts.tokens import create_email_verification_token

VERIFY_EMAIL_URL = reverse("email-verify")
RESEND_VERIFICATION_URL = reverse("email-resend")


@pytest.mark.django_db
class TestEmailVerification:
    def test_user_can_verify_email(self, api_client):
        user = User.objects.create_user(
            email="customer@example.com",
            password="StrongPassword123!",
        )

        token = create_email_verification_token(user.id)

        response = api_client.post(
            VERIFY_EMAIL_URL,
            {"token": token},
            format="json",
        )

        assert response.status_code == status.HTTP_200_OK

        user.refresh_from_db()
        assert user.is_email_verified is True

    def test_verification_rejects_invalid_token(self, api_client):
        response = api_client.post(
            VERIFY_EMAIL_URL,
            {"token": "this-is-not-a-valid-token"},
            format="json",
        )

        assert response.status_code == status.HTTP_400_BAD_REQUEST

    def test_verification_requires_token(self, api_client):
        response = api_client.post(
            VERIFY_EMAIL_URL,
            {},
            format="json",
        )

        assert response.status_code == status.HTTP_400_BAD_REQUEST

    def test_verification_rejects_nonexistent_user(self, api_client):
        nonexistent_user_id = uuid.uuid4()
        token = create_email_verification_token(user_id=nonexistent_user_id)

        response = api_client.post(
            VERIFY_EMAIL_URL,
            {"token": token},
            format="json",
        )

        assert response.status_code == status.HTTP_400_BAD_REQUEST

    def test_verification_handles_already_verified_user(
        self,
        api_client,
    ):
        user = User.objects.create_user(
            email="customer@example.com",
            password="StrongPassword123!",
            is_email_verified=True,
        )

        token = create_email_verification_token(user.id)

        response = api_client.post(
            VERIFY_EMAIL_URL,
            {"token": token},
            format="json",
        )

        assert response.status_code == status.HTTP_200_OK

        assert response.data["detail"] == ("Email is already verified.")

    @override_settings(EMAIL_VERIFICATION_TOKEN_MAX_AGE=0)
    def test_verification_rejects_expired_token(
        self,
        api_client,
    ):
        user = User.objects.create_user(
            email="customer@example.com",
            password="StrongPassword123!",
        )

        token = create_email_verification_token(user.id)

        response = api_client.post(
            VERIFY_EMAIL_URL,
            {"token": token},
            format="json",
        )

        assert response.status_code == status.HTTP_400_BAD_REQUEST

        user.refresh_from_db()
        assert user.is_email_verified is False


@pytest.mark.django_db
class TestResendVerification:
    def test_can_resend_verification_email(self, api_client):
        user = User.objects.create_user(
            email="customer@example.com",
            password="StrongPassword123!",
            is_email_verified=False,
        )

        response = api_client.post(
            RESEND_VERIFICATION_URL,
            {"email": user.email},
            format="json",
        )

        assert response.status_code == status.HTTP_200_OK

        assert len(mail.outbox) == 1

        assert mail.outbox[0].to == ["customer@example.com"]

    def test_resend_does_not_reveal_if_email_exists(
        self,
        api_client,
    ):
        response = api_client.post(
            RESEND_VERIFICATION_URL,
            {"email": "doesnotexist@example.com"},
            format="json",
        )

        assert response.status_code == status.HTTP_200_OK

        assert len(mail.outbox) == 0

    def test_resend_does_not_send_email_to_verified_user(
        self,
        api_client,
    ):
        User.objects.create_user(
            email="customer@example.com",
            password="StrongPassword123!",
            is_email_verified=True,
        )

        response = api_client.post(
            RESEND_VERIFICATION_URL,
            {"email": "customer@example.com"},
            format="json",
        )

        assert response.status_code == status.HTTP_200_OK

        assert len(mail.outbox) == 0

    def test_resend_rejects_invalid_email(self, api_client):
        response = api_client.post(
            RESEND_VERIFICATION_URL,
            {"email": "not-an-email"},
            format="json",
        )

        assert response.status_code == status.HTTP_400_BAD_REQUEST

        assert "email" in response.data
