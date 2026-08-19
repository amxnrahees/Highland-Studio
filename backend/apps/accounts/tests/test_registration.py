import pytest
from django.core import mail
from django.urls import reverse
from rest_framework import status

from apps.accounts.models import User

REGISTER_URL = reverse("register")


@pytest.mark.django_db
class TestRegistration:
    def test_user_can_register(self, api_client, valid_registration_data):
        response = api_client.post(
            REGISTER_URL,
            valid_registration_data,
            format="json",
        )

        assert response.status_code == status.HTTP_201_CREATED

        user = User.objects.get(email=valid_registration_data["email"])

        assert user.first_name == "John"
        assert user.last_name == "Doe"
        assert user.is_active is True
        assert user.is_email_verified is False

        assert user.password != valid_registration_data["password"]
        assert user.check_password(valid_registration_data["password"])

    def test_registration_returns_expected_data(
        self, api_client, valid_registration_data
    ):
        response = api_client.post(
            REGISTER_URL,
            valid_registration_data,
            format="json",
        )

        assert response.status_code == status.HTTP_201_CREATED

        assert response.data["email"] == (valid_registration_data["email"])
        assert response.data["first_name"] == (valid_registration_data["first_name"])
        assert response.data["last_name"] == (valid_registration_data["last_name"])

    def test_password_is_not_returned(self, api_client, valid_registration_data):
        response = api_client.post(
            REGISTER_URL,
            valid_registration_data,
            format="json",
        )

        assert response.status_code == status.HTTP_201_CREATED

        assert "password" not in response.data
        assert "password_confirm" not in response.data

    def test_duplicate_email_is_rejected(self, api_client, valid_registration_data):
        User.objects.create_user(
            email=valid_registration_data["email"],
            password="ExistingPassword123!",
        )

        response = api_client.post(
            REGISTER_URL,
            valid_registration_data,
            format="json",
        )

        assert response.status_code == status.HTTP_400_BAD_REQUEST
        assert "email" in response.data

        assert User.objects.filter(email=valid_registration_data["email"]).count() == 1

    def test_password_confirmation_must_match(
        self, api_client, valid_registration_data
    ):
        valid_registration_data["password_confirm"] = "DifferentPassword123!"

        response = api_client.post(
            REGISTER_URL,
            valid_registration_data,
            format="json",
        )

        assert response.status_code == status.HTTP_400_BAD_REQUEST

        assert "password_confirm" in response.data

        assert not User.objects.filter(email=valid_registration_data["email"]).exists()

    def test_invalid_email_is_rejected(self, api_client, valid_registration_data):
        valid_registration_data["email"] = "invalid-email"

        response = api_client.post(
            REGISTER_URL,
            valid_registration_data,
            format="json",
        )

        assert response.status_code == status.HTTP_400_BAD_REQUEST
        assert "email" in response.data
        assert User.objects.count() == 0

    def test_registration_requires_email(self, api_client, valid_registration_data):
        valid_registration_data.pop("email")

        response = api_client.post(
            REGISTER_URL,
            valid_registration_data,
            format="json",
        )

        assert response.status_code == status.HTTP_400_BAD_REQUEST

        assert "email" in response.data

    def test_email_is_normalized(self, api_client, valid_registration_data):
        valid_registration_data["email"] = "  CUSTOMER@EXAMPLE.COM  "

        response = api_client.post(
            REGISTER_URL,
            valid_registration_data,
            format="json",
        )

        assert response.status_code == status.HTTP_201_CREATED

        user = User.objects.get()
        assert user.email == "customer@example.com"

    @pytest.mark.parametrize(
        "password",
        [
            "123",
            "password",
            "12345678",
        ],
    )
    def test_weak_password_is_rejected(
        self, api_client, valid_registration_data, password
    ):
        valid_registration_data["password"] = password
        valid_registration_data["password_confirm"] = password

        response = api_client.post(
            REGISTER_URL,
            valid_registration_data,
            format="json",
        )

        assert response.status_code == status.HTTP_400_BAD_REQUEST

        assert "password" in response.data

        assert User.objects.count() == 0

    def test_email_verification_email_is_sent(
        self, api_client, valid_registration_data
    ):
        response = api_client.post(
            REGISTER_URL,
            valid_registration_data,
            format="json",
        )

        assert response.status_code == status.HTTP_201_CREATED

        assert len(mail.outbox) == 1

        email = mail.outbox[0]

        assert email.to == [valid_registration_data["email"]]
        assert "verify" in email.subject.lower()
