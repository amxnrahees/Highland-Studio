import pytest
from django.urls import reverse
from rest_framework import status
from rest_framework_simplejwt.exceptions import TokenError
from rest_framework_simplejwt.tokens import RefreshToken

from apps.accounts.models import User
from common.constants.accounts import REFRESH_TOKEN_COOKIE_NAME

LOGOUT_URL = reverse("logout")
REFRESH_URL = reverse("token-refresh")


@pytest.mark.django_db
class TestLogout:
    def test_user_can_logout(self, api_client):
        user = User.objects.create_user(
            email="customer@example.com",
            password="StrongPassword123!",
            is_email_verified=True,
        )

        refresh = RefreshToken.for_user(user)

        api_client.cookies[REFRESH_TOKEN_COOKIE_NAME] = str(refresh)

        response = api_client.post(
            LOGOUT_URL,
            {},
            format="json",
        )

        assert response.status_code == status.HTTP_200_OK

    def test_logout_blacklists_refresh_token(self, api_client):
        user = User.objects.create_user(
            email="customer@example.com",
            password="StrongPassword123!",
            is_email_verified=True,
        )

        refresh = RefreshToken.for_user(user)

        api_client.cookies[REFRESH_TOKEN_COOKIE_NAME] = str(refresh)

        response = api_client.post(
            LOGOUT_URL,
            {},
            format="json",
        )

        assert response.status_code == status.HTTP_200_OK

        with pytest.raises(TokenError):
            RefreshToken(str(refresh))

    def test_blacklisted_token_cannot_be_used(self, api_client):
        user = User.objects.create_user(
            email="customer@example.com",
            password="StrongPassword123!",
            is_email_verified=True,
        )

        refresh = RefreshToken.for_user(user)

        api_client.cookies[REFRESH_TOKEN_COOKIE_NAME] = str(refresh)

        logout_response = api_client.post(
            LOGOUT_URL,
            {},
            format="json",
        )

        assert logout_response.status_code == status.HTTP_200_OK

        api_client.cookies[REFRESH_TOKEN_COOKIE_NAME] = str(refresh)

        refresh_response = api_client.post(
            REFRESH_URL,
            {},
            format="json",
        )

        assert refresh_response.status_code in [
            status.HTTP_400_BAD_REQUEST,
            status.HTTP_401_UNAUTHORIZED,
        ]

    def test_logout_deletes_refresh_cookie(self, api_client):
        user = User.objects.create_user(
            email="customer@example.com",
            password="StrongPassword123!",
            is_email_verified=True,
        )

        refresh = RefreshToken.for_user(user)

        api_client.cookies[REFRESH_TOKEN_COOKIE_NAME] = str(refresh)

        response = api_client.post(
            LOGOUT_URL,
            {},
            format="json",
        )

        assert response.status_code == status.HTTP_200_OK

        assert REFRESH_TOKEN_COOKIE_NAME in response.cookies

        cookie = response.cookies[REFRESH_TOKEN_COOKIE_NAME]

        assert cookie["max-age"] == 0

    def test_logout_without_refresh_token_succeeds(self, api_client):
        response = api_client.post(
            LOGOUT_URL,
            {},
            format="json",
        )

        assert response.status_code == status.HTTP_200_OK
