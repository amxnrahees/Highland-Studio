from django.db import transaction
from rest_framework import status
from rest_framework.exceptions import PermissionDenied
from rest_framework.generics import (
    ListCreateAPIView,
    RetrieveUpdateAPIView,
    RetrieveUpdateDestroyAPIView,
)
from rest_framework.response import Response
from rest_framework.views import APIView

from common.permissions import IsCustomer

from .models import Address, CustomerProfile
from .serializers import AddressSerializer, CustomerProfileSerializer


class CustomerProfileView(RetrieveUpdateAPIView):
    permission_classes = [IsCustomer]
    serializer_class = CustomerProfileSerializer

    def get_object(self) -> CustomerProfile:
        if self.request.user.is_staff:
            raise PermissionDenied("Staff users do not have a customer profile.")

        return self.request.user.customer_profile


class AddressListCreateView(ListCreateAPIView):
    permission_classes = [IsCustomer]
    serializer_class = AddressSerializer

    def get_queryset(self):
        return Address.objects.filter(
            customer=self.request.user.customer_profile
        ).order_by("-is_default", "-created_at")

    @transaction.atomic
    def perform_create(self, serializer):
        customer = self.request.user.customer_profile
        address_type = serializer.validated_data["address_type"]

        has_address = Address.objects.filter(
            customer=customer,
            address_type=address_type,
        ).exists()

        serializer.save(
            customer=customer,
            is_default=not has_address,
        )


class AddressDetailView(RetrieveUpdateDestroyAPIView):
    permission_classes = [IsCustomer]
    serializer_class = AddressSerializer

    def get_queryset(self):
        return Address.objects.filter(customer=self.request.user.customer_profile)

    @transaction.atomic
    def perform_update(self, serializer):
        address = self.get_object()
        old_address_type = address.address_type
        old_is_default = address.is_default

        new_address_type = serializer.validated_data.get(
            "address_type", old_address_type
        )

        if new_address_type != old_address_type:
            serializer.save(is_default=False)

            if old_is_default:
                replacement = (
                    Address.objects.filter(
                        customer=address.customer,
                        address_type=old_address_type,
                    )
                    .exclude(id=address.id)
                    .order_by("-created_at")
                    .first()
                )

                if replacement:
                    replacement.is_default = True
                    replacement.save(update_fields=["is_default", "updated_at"])

            return

        serializer.save()

    @transaction.atomic
    def perform_destroy(self, instance):
        customer = instance.customer
        address_type = instance.address_type
        was_default = instance.is_default

        instance.delete()

        if was_default:
            replacement = (
                Address.objects.filter(
                    customer=customer,
                    address_type=address_type,
                )
                .order_by("-created_at")
                .first()
            )

            if replacement:
                replacement.is_default = True
                replacement.save(update_fields=["is_default", "updated_at"])


class SetDefaultAddressView(APIView):
    permission_classes = [IsCustomer]

    @transaction.atomic
    def post(self, request, pk):
        customer = request.user.customer_profile

        try:
            address = Address.objects.get(id=pk, customer=customer)
        except Address.DoesNotExist:
            return Response(
                {"detail": "Address not found."},
                status=status.HTTP_404_NOT_FOUND,
            )

        Address.objects.filter(
            customer=customer,
            address_type=address.address_type,
            is_default=True,
        ).exclude(id=address.id).update(is_default=False)

        address.is_default = True
        address.save(update_fields=["is_default", "updated_at"])

        serializer = AddressSerializer(address)

        return Response(
            serializer.data,
            status=status.HTTP_200_OK,
        )
