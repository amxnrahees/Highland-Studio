from django.urls import path

from .views import (
    AddressDetailView,
    AddressListCreateView,
    CustomerProfileView,
    SetDefaultAddressView,
)

urlpatterns = [
    path("profile/", CustomerProfileView.as_view(), name="profile"),
    path("addresses/", AddressListCreateView.as_view(), name="address-list-create"),
    path("addresses/<uuid:pk>/", AddressDetailView.as_view(), name="address-detail"),
    path(
        "addresses/<uuid:pk>/set-default/",
        SetDefaultAddressView.as_view(),
        name="address-set-default",
    ),
]
