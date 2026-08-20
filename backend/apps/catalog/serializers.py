from rest_framework import serializers

from apps.categories.serializers import CategorySerializer

from .models import (
    AttributeValue,
    Brand,
    Product,
    ProductImage,
    ProductVariant,
    VariantAttributeValue,
)


class BrandSerializer(serializers.ModelSerializer):
    class Meta:
        model = Brand
        fields = ["id", "name", "slug", "logo"]


class ProductImageSerializer(serializers.ModelSerializer):
    class Meta:
        model = ProductImage
        fields = ["id", "image", "alt_text", "display_order", "is_primary", "variant"]


class AttributeValueSerializer(serializers.ModelSerializer):
    attribute_name = serializers.CharField(
        source="attribute_definition.name", read_only=True
    )
    attribute_code = serializers.CharField(
        source="attribute_definition.code", read_only=True
    )

    class Meta:
        model = AttributeValue
        fields = ["id", "attribute_name", "attribute_code", "value"]


class VariantAttributeValueSerializer(serializers.ModelSerializer):
    attribute_value = AttributeValueSerializer(read_only=True)

    class Meta:
        model = VariantAttributeValue
        fields = ["attribute_value"]


class ProductVariantSerializer(serializers.ModelSerializer):
    attributes = VariantAttributeValueSerializer(
        source="attribute_values", many=True, read_only=True
    )
    effective_price = serializers.DecimalField(
        max_digits=10, decimal_places=2, read_only=True
    )
    is_in_stock = serializers.SerializerMethodField()
    images = ProductImageSerializer(many=True, read_only=True)

    class Meta:
        model = ProductVariant
        fields = [
            "id",
            "sku",
            "effective_price",
            "is_active",
            "attributes",
            "is_in_stock",
            "images",
        ]


class ProductListSerializer(serializers.ModelSerializer):
    brand = BrandSerializer(read_only=True)
    category = CategorySerializer(read_only=True)
    effective_price = serializers.DecimalField(
        max_digits=10, decimal_places=2, read_only=True
    )
    primary_image = serializers.SerializerMethodField()

    class Meta:
        model = Product
        fields = [
            "id",
            "name",
            "slug",
            "brand",
            "category",
            "gender",
            "base_price",
            "sale_price",
            "effective_price",
            "is_featured",
            "is_new_arrival",
            "is_bestseller",
            "average_rating",
            "review_count",
            "primary_image",
        ]

    def get_primary_image(self, product):
        images = list(product.images.all())
        primary = next(
            (img for img in images if img.is_primary), images[0] if images else None
        )
        return ProductImageSerializer(primary).data if primary else None


class ProductDetailSerializer(serializers.ModelSerializer):
    brand = BrandSerializer(read_only=True)
    category = CategorySerializer(read_only=True)
    effective_price = serializers.DecimalField(
        max_digits=10, decimal_places=2, read_only=True
    )
    variants = ProductVariantSerializer(many=True, read_only=True)
    images = ProductImageSerializer(many=True, read_only=True)

    class Meta:
        model = Product
        fields = [
            "id",
            "name",
            "slug",
            "description",
            "short_description",
            "brand",
            "category",
            "gender",
            "product_type",
            "base_price",
            "sale_price",
            "effective_price",
            "tax_class",
            "is_featured",
            "is_new_arrival",
            "is_bestseller",
            "tags",
            "specs",
            "average_rating",
            "review_count",
            "seo_title",
            "seo_description",
            "seo_keywords",
            "variants",
            "images",
            "created_at",
            "updated_at",
        ]
