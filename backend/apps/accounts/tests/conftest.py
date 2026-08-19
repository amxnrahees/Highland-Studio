import pytest
from rest_framework.test import APIClient


@pytest.fixture
def api_client():
    return APIClient()


@pytest.fixture
def valid_registration_data():
    return {
        "email": "customer@example.com",
        "first_name": "John",
        "last_name": "Doe",
        "password": "StrongPassword123!",
        "password_confirm": "StrongPassword123!",
    }
