import pytest
from django.urls import reverse
from rest_framework import status

from apps.customers.models import Address

ADDRESS_LIST_CREATE_URL = reverse("address-list-create")


def ADDRESS_DETAIL_URL(address_id):
    return reverse(
        "address-detail",
        kwargs={"pk": address_id},
    )


def ADDRESS_SET_DEFAULT_URL(address_id):
    return reverse(
        "address-set-default",
        kwargs={"pk": address_id},
    )


@pytest.mark.django_db
class TestCustomerAddress:
    def test_customer_can_list_addresses(self, authenticated_customer, create_address):
        create_address()

        response = authenticated_customer.get(ADDRESS_LIST_CREATE_URL)

        assert response.status_code == status.HTTP_200_OK
        assert len(response.data) == 1
        assert response.data[0]["city"] == "Kochi"

    def test_first_address_becomes_default(self, authenticated_customer, shipping_data):
        response = authenticated_customer.post(
            ADDRESS_LIST_CREATE_URL,
            shipping_data,
            format="json",
        )

        assert response.status_code == status.HTTP_201_CREATED
        assert response.data["is_default"] is True

        assert (
            Address.objects.filter(is_default=True, address_type="shipping").count()
            == 1
        )

    def test_second_address_is_not_default(
        self,
        authenticated_customer,
        shipping_data,
        create_address,
    ):
        create_address()

        response = authenticated_customer.post(
            ADDRESS_LIST_CREATE_URL,
            shipping_data,
            format="json",
        )

        assert response.status_code == status.HTTP_201_CREATED
        assert response.data["is_default"] is False

    def test_shipping_and_billing_can_each_have_default(
        self, authenticated_customer, shipping_data, billing_data
    ):
        shipping_response = authenticated_customer.post(
            ADDRESS_LIST_CREATE_URL,
            shipping_data,
            format="json",
        )

        billing_response = authenticated_customer.post(
            ADDRESS_LIST_CREATE_URL,
            billing_data,
            format="json",
        )

        assert shipping_response.status_code == status.HTTP_201_CREATED
        assert billing_response.status_code == status.HTTP_201_CREATED

        assert shipping_response.data["is_default"] is True
        assert billing_response.data["is_default"] is True


@pytest.mark.django_db
class TestAddressOwnership:
    def test_customer_cannot_access_another_customers_address(
        self, authenticated_customer, second_customer, create_address
    ):
        second_profile = second_customer.customer_profile
        address = create_address(customer=second_profile)

        response = authenticated_customer.get(
            ADDRESS_DETAIL_URL(address.id),
            format="json",
        )

        assert response.status_code == status.HTTP_404_NOT_FOUND

    def test_staff_cannot_access_customer_addresses(
        self,
        api_client,
        staff,
    ):
        api_client.force_authenticate(user=staff)

        response = api_client.get(ADDRESS_LIST_CREATE_URL)

        assert response.status_code == status.HTTP_403_FORBIDDEN

    def test_superuser_cannot_access_customer_addresses(
        self,
        api_client,
        superuser,
    ):
        api_client.force_authenticate(user=superuser)

        response = api_client.get(ADDRESS_LIST_CREATE_URL)

        assert response.status_code == status.HTTP_403_FORBIDDEN

    def test_unauthenticated_user_cannot_access_addresses(
        self,
        api_client,
    ):
        response = api_client.get(ADDRESS_LIST_CREATE_URL)

        assert response.status_code == status.HTTP_401_UNAUTHORIZED


@pytest.mark.django_db
class TestDefaultAddress:
    def test_customer_can_set_default_address(
        self, authenticated_customer, create_address
    ):
        address1 = create_address(line1="First Address", is_default=True)
        address2 = create_address(line1="Second Address", is_default=False)

        response = authenticated_customer.post(
            ADDRESS_SET_DEFAULT_URL(address2.id),
            format="json",
        )

        assert response.status_code == status.HTTP_200_OK

        address1.refresh_from_db()
        address2.refresh_from_db()

        assert address1.is_default is False
        assert address2.is_default is True

    def test_deleting_default_promotes_another_address(
        self, authenticated_customer, create_address
    ):
        address1 = create_address(line1="First Address", is_default=True)
        address2 = create_address(line1="Second Address", is_default=False)

        response = authenticated_customer.delete(ADDRESS_DETAIL_URL(address1.id))

        assert response.status_code == status.HTTP_204_NO_CONTENT

        address2.refresh_from_db()

        assert address2.is_default is True
