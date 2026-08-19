import pytest
from django.urls import reverse
from rest_framework import status
from rest_framework_simplejwt.tokens import AccessToken

from apps.accounts.models import User

CURRENT_USER_URL = reverse("current-user")


@pytest.mark.django_db
class TestCurrentUser:
    def test_authenticated_user_can_get_profile(self, api_client):
        user = User.objects.create_user(
            email="customer@example.com",
            password="StrongPassword123!",
            first_name="John",
            last_name="Doe",
            is_email_verified=True,
        )

        access_token = AccessToken.for_user(user)

        api_client.credentials(HTTP_AUTHORIZATION=(f"Bearer {access_token}"))

        response = api_client.get(CURRENT_USER_URL)

        assert response.status_code == status.HTTP_200_OK

    def test_current_user_returns_expected_data(self, api_client):
        user = User.objects.create_user(
            email="customer@example.com",
            password="StrongPassword123!",
            first_name="John",
            last_name="Doe",
            is_email_verified=True,
        )

        access_token = AccessToken.for_user(user)

        api_client.credentials(HTTP_AUTHORIZATION=(f"Bearer {access_token}"))

        response = api_client.get(CURRENT_USER_URL)

        assert response.status_code == status.HTTP_200_OK

        assert response.data["id"] == str(user.id)
        assert response.data["email"] == user.email
        assert response.data["first_name"] == user.first_name
        assert response.data["last_name"] == user.last_name

        assert response.data["is_email_verified"] is True

    def test_unauthenticated_user_cannot_access_current_user(self, api_client):
        response = api_client.get(CURRENT_USER_URL)

        assert response.status_code == (status.HTTP_401_UNAUTHORIZED)

    def test_invalid_access_token_is_rejected(self, api_client):
        api_client.credentials(HTTP_AUTHORIZATION=("Bearer invalid-token"))

        response = api_client.get(CURRENT_USER_URL)

        assert response.status_code == (status.HTTP_401_UNAUTHORIZED)

    def test_current_user_does_not_return_password(self, api_client):
        user = User.objects.create_user(
            email="customer@example.com",
            password="StrongPassword123!",
            is_email_verified=True,
        )

        access_token = AccessToken.for_user(user)

        api_client.credentials(HTTP_AUTHORIZATION=(f"Bearer {access_token}"))

        response = api_client.get(CURRENT_USER_URL)

        assert response.status_code == status.HTTP_200_OK

        assert "password" not in response.data
