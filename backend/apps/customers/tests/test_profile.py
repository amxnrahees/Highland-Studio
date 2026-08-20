import pytest

from apps.accounts.models import User
from apps.customers.models import CustomerProfile


@pytest.mark.django_db
class TestCustomerProfile:
    def test_profile_not_created_for_unverified_user(self):
        user = User.objects.create_user(
            email="customer@example.com",
            password="Password123!",
            is_email_verified=False,
        )

        assert not CustomerProfile.objects.filter(user=user).exists()

    def test_profile_created_when_user_becomes_verified(self):
        user = User.objects.create_user(
            email="customer@example.com",
            password="Password123!",
            is_email_verified=False,
            is_staff=False,
            is_superuser=False,
        )

        assert not CustomerProfile.objects.filter(user=user).exists()

        user.is_email_verified = True
        user.save(update_fields=["is_email_verified"])

        assert CustomerProfile.objects.filter(user=user).exists()

    def test_profile_not_created_for_staff_user(self):
        user = User.objects.create_user(
            email="staff@example.com",
            password="Password123!",
            is_email_verified=True,
            is_staff=True,
        )

        assert not CustomerProfile.objects.filter(user=user).exists()

    def test_profile_not_created_for_superuser(self):
        user = User.objects.create_superuser(
            email="admin@example.com",
            password="Password123!",
        )

        user.is_email_verified = True
        user.save(update_fields=["is_email_verified"])

        assert not CustomerProfile.objects.filter(user=user).exists()

    def test_profile_is_not_duplicated(self):
        user = User.objects.create_user(
            email="customer@example.com",
            password="Password123!",
            is_email_verified=False,
        )

        user.is_email_verified = True
        user.save(update_fields=["is_email_verified"])

        user.save()

        assert CustomerProfile.objects.filter(user=user).count() == 1
