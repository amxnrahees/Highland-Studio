from django.core.cache import cache
from django.db.models import Prefetch
from rest_framework import viewsets
from rest_framework.permissions import AllowAny
from rest_framework.response import Response

from common.constants.products import BRAND_LIST_CACHE_KEY, BRAND_LIST_CACHE_TTL

from .filters import ProductFilter
from .models import Brand, Product, ProductImage, ProductVariant
from .serializers import BrandSerializer, ProductDetailSerializer, ProductListSerializer


class BrandViewSet(viewsets.ReadOnlyModelViewSet):
    permission_classes = [AllowAny]
    lookup_field = "slug"
    serializer_class = BrandSerializer

    def get_queryset(self):
        return Brand.objects.filter(is_active=True).order_by("name")

    def list(self, request, *args, **kwargs):
        cached = cache.get(BRAND_LIST_CACHE_KEY)
        if cached is not None:
            return Response(cached)
        data = self.get_serializer(self.get_queryset(), many=True).data
        cache.set(BRAND_LIST_CACHE_KEY, data, BRAND_LIST_CACHE_TTL)
        return Response(data)


class ProductViewSet(viewsets.ReadOnlyModelViewSet):
    permission_classes = [AllowAny]
    lookup_field = "slug"
    filterset_class = ProductFilter
    search_fields = ["name", "brand__name", "tags"]
    ordering_fields = ["base_price", "created_at", "name"]
    ordering = ["-created_at"]

    def get_serializer_class(self):
        return (
            ProductDetailSerializer
            if self.action == "retrieve"
            else ProductListSerializer
        )

    def get_queryset(self):
        base = Product.objects.filter(status="active")

        if self.action == "retrieve":
            return base.select_related("brand", "category").prefetch_related(
                Prefetch(
                    "variants",
                    queryset=ProductVariant.objects.select_related(
                        "inventory"
                    ).prefetch_related(
                        "attribute_values__attribute_value__attribute_definition",
                        "images",
                    ),
                ),
                "images",
            )

        return base.select_related("brand", "category").prefetch_related(
            Prefetch(
                "images",
                queryset=ProductImage.objects.filter(variant__isnull=True).order_by(
                    "-is_primary", "display_order"
                ),
            )
        )
