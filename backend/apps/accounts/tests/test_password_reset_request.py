import pytest
from django.core import mail
from django.urls import reverse
from rest_framework import status

from apps.accounts.models import User

PASSWORD_RESET_REQUEST_URL = reverse("password-reset-request")


@pytest.mark.django_db
class TestPasswordResetRequest:
    def test_registered_user_receives_reset_email(self, api_client):
        user = User.objects.create_user(
            email="customer@example.com",
            password="OldPassword123!",
            is_email_verified=True,
        )

        response = api_client.post(
            PASSWORD_RESET_REQUEST_URL,
            {"email": user.email},
            format="json",
        )

        assert response.status_code == status.HTTP_200_OK

        assert len(mail.outbox) == 1

        assert user.email in mail.outbox[0].to

    def test_nonexistent_email_returns_success(self, api_client):
        response = api_client.post(
            PASSWORD_RESET_REQUEST_URL,
            {
                "email": "unknown@example.com",
            },
            format="json",
        )

        assert response.status_code == status.HTTP_200_OK

        assert len(mail.outbox) == 0

    def test_existing_and_nonexistent_email_have_same_response(self, api_client):
        User.objects.create_user(
            email="customer@example.com",
            password="Password123!",
            is_email_verified=True,
        )

        existing_response = api_client.post(
            PASSWORD_RESET_REQUEST_URL,
            {"email": "customer@example.com"},
            format="json",
        )

        nonexistent_response = api_client.post(
            PASSWORD_RESET_REQUEST_URL,
            {"email": "unknown@example.com"},
            format="json",
        )

        assert existing_response.status_code == nonexistent_response.status_code

        assert existing_response.data == nonexistent_response.data

    def test_invalid_email_is_rejected(self, api_client):
        response = api_client.post(
            PASSWORD_RESET_REQUEST_URL,
            {"email": "not-an-email"},
            format="json",
        )

        assert response.status_code == status.HTTP_400_BAD_REQUEST

        assert "email" in response.data

    def test_email_is_required(self, api_client):
        response = api_client.post(
            PASSWORD_RESET_REQUEST_URL,
            {},
            format="json",
        )

        assert response.status_code == status.HTTP_400_BAD_REQUEST

        assert "email" in response.data
