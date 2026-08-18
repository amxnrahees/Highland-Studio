import pytest
from django.core import mail
from django.urls import reverse
from rest_framework import status
from rest_framework.test import APIClient

from apps.accounts.models import User

REGISTER_URL = reverse("register")


@pytest.fixture
def api_client():
    return APIClient()


@pytest.mark.django_db
class TestRegistration:
    def test_user_can_register(self, api_client):
        payload = {
            "email": "customer@example.com",
            "first_name": "John",
            "last_name": "Doe",
            "password": "StrongPassword123!",
            "password_confirm": "StrongPassword123!",
        }

        response = api_client.post(
            REGISTER_URL,
            payload,
            format="json",
        )

        assert response.status_code == status.HTTP_201_CREATED

        user = User.objects.get(email="customer@example.com")

        assert user.first_name == "John"
        assert user.last_name == "Doe"
        assert user.is_active is True
        assert user.is_email_verified is False
        assert user.check_password("StrongPassword123!")

    def test_password_is_not_returned(self, api_client):
        payload = {
            "email": "customer@example.com",
            "first_name": "John",
            "last_name": "Doe",
            "password": "StrongPassword123!",
            "password_confirm": "StrongPassword123!",
        }

        response = api_client.post(
            REGISTER_URL,
            payload,
            format="json",
        )

        assert response.status_code == status.HTTP_201_CREATED

        assert "password" not in response.data
        assert "password_confirm" not in response.data

    def test_duplicate_email_is_rejected(self, api_client):
        User.objects.create_user(
            email="customer@example.com",
            password="StrongPassword123!",
        )

        payload = {
            "email": "customer@example.com",
            "first_name": "Another",
            "last_name": "Customer",
            "password": "StrongPassword123!",
            "password_confirm": "StrongPassword123!",
        }

        response = api_client.post(
            REGISTER_URL,
            payload,
            format="json",
        )

        assert response.status_code == status.HTTP_400_BAD_REQUEST
        assert "email" in response.data

        assert User.objects.filter(email="customer@example.com").count() == 1

    def test_password_confirmation_must_match(self, api_client):
        payload = {
            "email": "customer@example.com",
            "first_name": "John",
            "last_name": "Doe",
            "password": "StrongPassword123!",
            "password_confirm": "DifferentPassword123!",
        }

        response = api_client.post(
            REGISTER_URL,
            payload,
            format="json",
        )

        assert response.status_code == status.HTTP_400_BAD_REQUEST

        assert "password_confirm" in response.data

        assert not User.objects.filter(email="customer@example.com").exists()

    def test_invalid_email_is_rejected(self, api_client):
        payload = {
            "email": "not-an-email",
            "first_name": "John",
            "last_name": "Doe",
            "password": "StrongPassword123!",
            "password_confirm": "StrongPassword123!",
        }

        response = api_client.post(
            REGISTER_URL,
            payload,
            format="json",
        )

        assert response.status_code == status.HTTP_400_BAD_REQUEST
        assert "email" in response.data

    def test_email_is_normalized(self, api_client):
        payload = {
            "email": "CUSTOMER@EXAMPLE.COM",
            "first_name": "John",
            "last_name": "Doe",
            "password": "StrongPassword123!",
            "password_confirm": "StrongPassword123!",
        }

        response = api_client.post(
            REGISTER_URL,
            payload,
            format="json",
        )

        assert response.status_code == status.HTTP_201_CREATED

        assert User.objects.filter(email="customer@example.com").exists()

    def test_weak_password_is_rejected(self, api_client):
        payload = {
            "email": "customer@example.com",
            "first_name": "John",
            "last_name": "Doe",
            "password": "123",
            "password_confirm": "123",
        }

        response = api_client.post(
            REGISTER_URL,
            payload,
            format="json",
        )

        assert response.status_code == status.HTTP_400_BAD_REQUEST

        assert not User.objects.filter(email="customer@example.com").exists()

    def test_email_verification_email_is_sent(self, api_client):
        payload = {
            "email": "customer@example.com",
            "first_name": "John",
            "last_name": "Doe",
            "password": "StrongPassword123!",
            "password_confirm": "StrongPassword123!",
        }

        response = api_client.post(
            REGISTER_URL,
            payload,
            format="json",
        )

        assert response.status_code == status.HTTP_201_CREATED

        assert len(mail.outbox) == 1

        email = mail.outbox[0]

        assert email.to == ["customer@example.com"]
        assert "verify" in email.subject.lower()
