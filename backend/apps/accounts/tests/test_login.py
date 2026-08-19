import pytest
from django.urls import reverse
from rest_framework import status

from apps.accounts.models import User
from common.constants.accounts import REFRESH_TOKEN_COOKIE_NAME

LOGIN_URL = reverse("login")


@pytest.mark.django_db
class TestLogin:
    def test_verified_user_can_login(self, api_client):
        user = User.objects.create_user(
            email="customer@example.com",
            password="StrongPassword123!",
            is_email_verified=True,
        )

        payload = {
            "email": user.email,
            "password": "StrongPassword123!",
        }

        response = api_client.post(
            LOGIN_URL,
            payload,
            format="json",
        )

        assert response.status_code == status.HTTP_200_OK

        assert "access" in response.data
        assert REFRESH_TOKEN_COOKIE_NAME in response.cookies

    def test_login_does_not_return_refresh_token(self, api_client):
        user = User.objects.create_user(
            email="customer@example.com",
            password="StrongPassword123!",
            is_email_verified=True,
        )

        response = api_client.post(
            LOGIN_URL,
            {"email": user.email, "password": "StrongPassword123!"},
            format="json",
        )

        assert response.status_code == status.HTTP_200_OK

        assert "refresh" not in response.data
        assert "access" in response.data

    def test_unverified_user_cannot_login(self, api_client):
        user = User.objects.create_user(
            email="customer@example.com",
            password="StrongPassword123!",
            is_email_verified=False,
        )

        response = api_client.post(
            LOGIN_URL,
            {"email": user.email, "password": "StrongPassword123!"},
            format="json",
        )

        assert response.status_code == status.HTTP_400_BAD_REQUEST

        assert "detail" in response.data
        assert "access" not in response.data
        assert REFRESH_TOKEN_COOKIE_NAME not in response.cookies

    def test_login_rejects_wrong_password(
        self,
        api_client,
    ):
        user = User.objects.create_user(
            email="customer@example.com",
            password="StrongPassword123!",
            is_email_verified=True,
        )

        response = api_client.post(
            LOGIN_URL,
            {"email": user.email, "password": "WrongPassword123!"},
            format="json",
        )

        assert response.status_code == status.HTTP_400_BAD_REQUEST

        assert "access" not in response.data
        assert REFRESH_TOKEN_COOKIE_NAME not in response.cookies

    def test_login_rejects_nonexistent_user(self, api_client):
        response = api_client.post(
            LOGIN_URL,
            {"email": "doesnotexist@example.com", "password": "StrongPassword123!"},
            format="json",
        )

        assert response.status_code == status.HTTP_400_BAD_REQUEST

        assert "access" not in response.data
        assert REFRESH_TOKEN_COOKIE_NAME not in response.cookies

    def test_inactive_user_cannot_login(self, api_client):
        user = User.objects.create_user(
            email="customer@example.com",
            password="StrongPassword123!",
            is_email_verified=True,
            is_active=False,
        )

        response = api_client.post(
            LOGIN_URL,
            {"email": user.email, "password": "StrongPassword123!"},
            format="json",
        )

        assert response.status_code == status.HTTP_400_BAD_REQUEST

        assert "access" not in response.data
        assert REFRESH_TOKEN_COOKIE_NAME not in response.cookies

    def test_login_requires_email(self, api_client):
        response = api_client.post(
            LOGIN_URL,
            {"password": "StrongPassword123!"},
            format="json",
        )

        assert response.status_code == status.HTTP_400_BAD_REQUEST

        assert "email" in response.data

    def test_login_requires_password(self, api_client):
        response = api_client.post(
            LOGIN_URL,
            {"email": "customer@example.com"},
            format="json",
        )

        assert response.status_code == status.HTTP_400_BAD_REQUEST

        assert "password" in response.data

    def test_login_normalizes_email(self, api_client):
        User.objects.create_user(
            email="customer@example.com",
            password="StrongPassword123!",
            is_email_verified=True,
        )

        response = api_client.post(
            LOGIN_URL,
            {"email": "  CUSTOMER@EXAMPLE.COM  ", "password": "StrongPassword123!"},
            format="json",
        )

        assert response.status_code == status.HTTP_200_OK

        assert "access" in response.data

    def test_login_sets_refresh_token_cookie(self, api_client):
        user = User.objects.create_user(
            email="customer@example.com",
            password="StrongPassword123!",
            is_email_verified=True,
        )

        response = api_client.post(
            LOGIN_URL,
            {"email": user.email, "password": "StrongPassword123!"},
            format="json",
        )

        assert response.status_code == status.HTTP_200_OK

        cookie = response.cookies[REFRESH_TOKEN_COOKIE_NAME]

        assert cookie.value
        assert cookie["httponly"]
