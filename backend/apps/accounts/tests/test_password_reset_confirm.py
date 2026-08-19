import uuid

import pytest
from django.core import signing
from django.urls import reverse
from rest_framework import status

from apps.accounts.models import User
from apps.accounts.tokens import create_password_reset_token
from common.constants.accounts import PASSWORD_RESET_SALT

PASSWORD_RESET_CONFIRM_URL = reverse("password-reset-confirm")


@pytest.mark.django_db
class TestPasswordResetConfirm:
    def test_user_can_reset_password(self, api_client):
        user = User.objects.create_user(
            email="customer@example.com",
            password="OldPassword123!",
            is_email_verified=True,
        )

        token = create_password_reset_token(user)

        response = api_client.post(
            PASSWORD_RESET_CONFIRM_URL,
            {
                "token": token,
                "new_password": "NewPassword456!",
                "new_password_confirm": ("NewPassword456!"),
            },
            format="json",
        )

        assert response.status_code == status.HTTP_200_OK

        user.refresh_from_db()

        assert user.check_password("NewPassword456!")

        assert not user.check_password("OldPassword123!")

    def test_reset_rejects_mismatched_passwords(self, api_client):
        user = User.objects.create_user(
            email="customer@example.com",
            password="OldPassword123!",
        )

        token = create_password_reset_token(user)

        response = api_client.post(
            PASSWORD_RESET_CONFIRM_URL,
            {
                "token": token,
                "new_password": "NewPassword456!",
                "new_password_confirm": ("DifferentPassword456!"),
            },
            format="json",
        )

        assert response.status_code == status.HTTP_400_BAD_REQUEST

        assert "new_password_confirm" in response.data

        user.refresh_from_db()

        assert user.check_password("OldPassword123!")

    def test_reset_rejects_invalid_token(self, api_client):
        response = api_client.post(
            PASSWORD_RESET_CONFIRM_URL,
            {
                "token": "invalid-token",
                "new_password": "NewPassword456!",
                "new_password_confirm": ("NewPassword456!"),
            },
            format="json",
        )

        assert response.status_code == status.HTTP_400_BAD_REQUEST

        assert "token" in response.data

    def test_reset_rejects_nonexistent_user(self, api_client):
        nonexistent_user_id = uuid.uuid4()

        token = signing.dumps(
            {
                "user_id": str(nonexistent_user_id),
                "password": "fake-password-hash",
            },
            salt=PASSWORD_RESET_SALT,
        )

        response = api_client.post(
            PASSWORD_RESET_CONFIRM_URL,
            {
                "token": token,
                "new_password": "NewPassword456!",
                "new_password_confirm": "NewPassword456!",
            },
            format="json",
        )

        assert response.status_code == status.HTTP_400_BAD_REQUEST

        assert "token" in response.data

    def test_reset_rejects_weak_password(self, api_client):
        user = User.objects.create_user(
            email="customer@example.com",
            password="OldPassword123!",
        )

        token = create_password_reset_token(user)

        response = api_client.post(
            PASSWORD_RESET_CONFIRM_URL,
            {
                "token": token,
                "new_password": "123",
                "new_password_confirm": "123",
            },
            format="json",
        )

        assert response.status_code == status.HTTP_400_BAD_REQUEST

        user.refresh_from_db()

        assert user.check_password("OldPassword123!")

    def test_reset_requires_token(self, api_client):
        response = api_client.post(
            PASSWORD_RESET_CONFIRM_URL,
            {
                "new_password": "NewPassword456!",
                "new_password_confirm": ("NewPassword456!"),
            },
            format="json",
        )

        assert response.status_code == status.HTTP_400_BAD_REQUEST

        assert "token" in response.data

    def test_password_reset_token_cannot_be_reused(self, api_client):
        user = User.objects.create_user(
            email="customer@example.com",
            password="OldPassword123!",
        )

        token = create_password_reset_token(user)

        payload = {
            "token": token,
            "new_password": "NewPassword456!",
            "new_password_confirm": "NewPassword456!",
        }

        first_response = api_client.post(
            PASSWORD_RESET_CONFIRM_URL,
            payload,
            format="json",
        )

        assert first_response.status_code == status.HTTP_200_OK

        second_response = api_client.post(
            PASSWORD_RESET_CONFIRM_URL,
            {
                "token": token,
                "new_password": "AnotherPassword789!",
                "new_password_confirm": ("AnotherPassword789!"),
            },
            format="json",
        )

        assert second_response.status_code == status.HTTP_400_BAD_REQUEST

        assert "token" in second_response.data
