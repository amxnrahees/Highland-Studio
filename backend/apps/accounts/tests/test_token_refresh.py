import pytest
from django.urls import reverse
from rest_framework import status
from rest_framework_simplejwt.tokens import RefreshToken

from apps.accounts.models import User
from common.constants.accounts import REFRESH_TOKEN_COOKIE_NAME

REFRESH_URL = reverse("token-refresh")


@pytest.mark.django_db
class TestTokenRefresh:
    def test_user_can_refresh_access_token(self, api_client):
        user = User.objects.create_user(
            email="customer@example.com",
            password="StrongPassword123!",
            is_email_verified=True,
        )

        refresh = RefreshToken.for_user(user)

        api_client.cookies[REFRESH_TOKEN_COOKIE_NAME] = str(refresh)

        response = api_client.post(
            REFRESH_URL,
            {},
            format="json",
        )

        assert response.status_code == status.HTTP_200_OK

        assert "access" in response.data

    def test_refresh_does_not_return_token_in_json(self, api_client):
        user = User.objects.create_user(
            email="customer@example.com",
            password="StrongPassword123!",
            is_email_verified=True,
        )

        refresh = RefreshToken.for_user(user)

        api_client.cookies[REFRESH_TOKEN_COOKIE_NAME] = str(refresh)

        response = api_client.post(
            REFRESH_URL,
            {},
            format="json",
        )

        assert response.status_code == status.HTTP_200_OK

        assert "access" in response.data
        assert "refresh" not in response.data

    def test_refresh_requires_cookie(self, api_client):
        response = api_client.post(
            REFRESH_URL,
            {},
            format="json",
        )

        assert response.status_code == status.HTTP_400_BAD_REQUEST

        assert "detail" in response.data

    def test_refresh_rejects_invalid_token(self, api_client):
        api_client.cookies[REFRESH_TOKEN_COOKIE_NAME] = "invalid-token"

        response = api_client.post(
            REFRESH_URL,
            {},
            format="json",
        )

        assert response.status_code == status.HTTP_401_UNAUTHORIZED
        assert response.data["detail"] == "Token is invalid."

    def test_refresh_rotates_refresh_token(self, api_client):
        user = User.objects.create_user(
            email="customer@example.com",
            password="StrongPassword123!",
            is_email_verified=True,
        )

        old_refresh = RefreshToken.for_user(user)

        api_client.cookies[REFRESH_TOKEN_COOKIE_NAME] = str(old_refresh)

        response = api_client.post(
            REFRESH_URL,
            {},
            format="json",
        )

        assert response.status_code == status.HTTP_200_OK

        assert REFRESH_TOKEN_COOKIE_NAME in response.cookies

        new_refresh = response.cookies[REFRESH_TOKEN_COOKIE_NAME].value

        assert new_refresh != str(old_refresh)
