import pytest
from django.urls import reverse
from rest_framework import status
from rest_framework_simplejwt.tokens import AccessToken

from apps.accounts.models import User

CHANGE_PASSWORD_URL = reverse("change-password")


@pytest.mark.django_db
class TestChangePassword:
    def test_authenticated_user_can_change_password(self, api_client):
        user = User.objects.create_user(
            email="customer@example.com",
            password="OldPassword123!",
            is_email_verified=True,
        )

        access_token = AccessToken.for_user(user)

        api_client.credentials(HTTP_AUTHORIZATION=(f"Bearer {access_token}"))

        response = api_client.post(
            CHANGE_PASSWORD_URL,
            {
                "current_password": "OldPassword123!",
                "new_password": "NewPassword456!",
                "new_password_confirm": ("NewPassword456!"),
            },
            format="json",
        )

        assert response.status_code == status.HTTP_200_OK

        user.refresh_from_db()

        assert user.check_password("NewPassword456!")

        assert not user.check_password("OldPassword123!")

    def test_change_password_rejects_wrong_current_password(self, api_client):
        user = User.objects.create_user(
            email="customer@example.com",
            password="OldPassword123!",
            is_email_verified=True,
        )

        access_token = AccessToken.for_user(user)

        api_client.credentials(HTTP_AUTHORIZATION=f"Bearer {access_token}")

        response = api_client.post(
            CHANGE_PASSWORD_URL,
            {
                "current_password": "WrongPassword123!",
                "new_password": "NewPassword456!",
                "new_password_confirm": ("NewPassword456!"),
            },
            format="json",
        )

        assert response.status_code == status.HTTP_400_BAD_REQUEST

        assert "current_password" in response.data

        user.refresh_from_db()

        assert user.check_password("OldPassword123!")

    def test_change_password_rejects_mismatched_passwords(self, api_client):
        user = User.objects.create_user(
            email="customer@example.com",
            password="OldPassword123!",
            is_email_verified=True,
        )

        access_token = AccessToken.for_user(user)

        api_client.credentials(HTTP_AUTHORIZATION=f"Bearer {access_token}")

        response = api_client.post(
            CHANGE_PASSWORD_URL,
            {
                "current_password": "OldPassword123!",
                "new_password": "NewPassword456!",
                "new_password_confirm": ("DifferentPassword456!"),
            },
            format="json",
        )

        assert response.status_code == status.HTTP_400_BAD_REQUEST

        assert "new_password_confirm" in response.data

    def test_change_password_requires_current_password(self, api_client):
        user = User.objects.create_user(
            email="customer@example.com",
            password="OldPassword123!",
            is_email_verified=True,
        )

        access_token = AccessToken.for_user(user)

        api_client.credentials(HTTP_AUTHORIZATION=f"Bearer {access_token}")

        response = api_client.post(
            CHANGE_PASSWORD_URL,
            {
                "new_password": "NewPassword456!",
                "new_password_confirm": ("NewPassword456!"),
            },
            format="json",
        )

        assert response.status_code == status.HTTP_400_BAD_REQUEST

        assert "current_password" in response.data

    def test_unauthenticated_user_cannot_change_password(self, api_client):
        response = api_client.post(
            CHANGE_PASSWORD_URL,
            {
                "current_password": "OldPassword123!",
                "new_password": "NewPassword456!",
                "new_password_confirm": ("NewPassword456!"),
            },
            format="json",
        )

        assert response.status_code == status.HTTP_401_UNAUTHORIZED

    def test_change_password_rejects_weak_password(self, api_client):
        user = User.objects.create_user(
            email="customer@example.com",
            password="OldPassword123!",
            is_email_verified=True,
        )

        access_token = AccessToken.for_user(user)

        api_client.credentials(HTTP_AUTHORIZATION=f"Bearer {access_token}")

        response = api_client.post(
            CHANGE_PASSWORD_URL,
            {
                "current_password": "OldPassword123!",
                "new_password": "123",
                "new_password_confirm": "123",
            },
            format="json",
        )

        assert response.status_code == status.HTTP_400_BAD_REQUEST

        user.refresh_from_db()

        assert user.check_password("OldPassword123!")
