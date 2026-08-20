import pytest
from rest_framework.test import APIClient

from apps.accounts.models import User
from apps.customers.models import Address, CustomerProfile


@pytest.fixture
def api_client():
    return APIClient()


@pytest.fixture
def customer(db):
    user = User.objects.create_user(
        email="customer@example.com",
        password="TestPassword123!",
        is_email_verified=True,
    )

    return user


@pytest.fixture
def customer_profile(customer):
    return CustomerProfile.objects.get(user=customer)


@pytest.fixture
def authenticated_customer(api_client, customer):
    api_client.force_authenticate(user=customer)
    return api_client


@pytest.fixture
def second_customer(db):
    return User.objects.create_user(
        email="customer2@example.com",
        password="TestPassword123!",
        is_email_verified=True,
    )


@pytest.fixture
def staff(db):
    return User.objects.create_user(
        email="staff@example.com",
        password="TestPassword123!",
        is_email_verified=True,
        is_staff=True,
    )


@pytest.fixture
def superuser(db):
    return User.objects.create_superuser(
        email="admin@example.com",
        password="TestPassword123!",
    )


@pytest.fixture
def shipping_data():
    return {
        "address_type": "shipping",
        "full_name": "Test Customer",
        "phone_number": "+919876543210",
        "line1": "Shipping Address",
        "line2": "",
        "city": "Kozhikode",
        "state": "Kerala",
        "postal_code": "673001",
        "country": "IN",
    }


@pytest.fixture
def billing_data():
    return {
        "address_type": "billing",
        "full_name": "Test Customer",
        "phone_number": "+919876543210",
        "line1": "Billing Address",
        "line2": "",
        "city": "Kozhikode",
        "state": "Kerala",
        "postal_code": "673001",
        "country": "IN",
    }


@pytest.fixture
def create_address(customer_profile):
    def _create_address(
        line1="123 Main Street",
        address_type="shipping",
        is_default=False,
        **kwargs,
    ):
        data = {
            "customer": customer_profile,
            "address_type": address_type,
            "full_name": "John Doe",
            "phone_number": "+919876543210",
            "line1": line1,
            "line2": "",
            "city": "Kochi",
            "state": "Kerala",
            "postal_code": "682001",
            "country": "IN",
            "is_default": is_default,
        }
        data.update(kwargs)
        return Address.objects.create(**data)

    return _create_address
