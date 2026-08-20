from django.contrib import admin

from .models import (
    AttributeDefinition,
    AttributeValue,
    Brand,
    Product,
    ProductImage,
    ProductVariant,
    VariantAttributeValue,
)


class ProductImageInline(admin.TabularInline):
    model = ProductImage
    extra = 1


class VariantAttributeValueInline(admin.TabularInline):
    model = VariantAttributeValue
    extra = 1


class ProductVariantInline(admin.StackedInline):
    model = ProductVariant
    extra = 1
    fields = ["sku", "barcode", "price_override", "is_active"]
    show_change_link = True


@admin.register(ProductVariant)
class ProductVariantAdmin(admin.ModelAdmin):
    list_display = ["sku", "product", "effective_price", "is_active"]
    list_filter = ["is_active"]
    search_fields = ["sku", "product__name"]
    inlines = [VariantAttributeValueInline]
    autocomplete_fields = ["product"]


@admin.register(Product)
class ProductAdmin(admin.ModelAdmin):
    list_display = [
        "name",
        "brand",
        "category",
        "gender",
        "status",
        "base_price",
        "sale_price",
        "average_rating",
        "review_count",
    ]
    list_filter = [
        "status",
        "gender",
        "is_featured",
        "is_new_arrival",
        "is_bestseller",
        "category",
        "brand",
    ]
    search_fields = ["name", "slug"]
    prepopulated_fields = {"slug": ("name",)}
    autocomplete_fields = ["brand", "category"]
    readonly_fields = [
        "average_rating",
        "review_count",
        "search_document",
        "created_at",
        "updated_at",
    ]
    inlines = [ProductVariantInline, ProductImageInline]
    fieldsets = (
        (None, {"fields": ("name", "slug", "description", "short_description")}),
        (
            "Classification",
            {"fields": ("brand", "category", "gender", "product_type", "tags")},
        ),
        (
            "Pricing",
            {"fields": ("base_price", "sale_price", "cost_price", "tax_class")},
        ),
        (
            "Status",
            {"fields": ("status", "is_featured", "is_new_arrival", "is_bestseller")},
        ),
        ("SEO", {"fields": ("seo_title", "seo_description", "seo_keywords")}),
        (
            "Ratings (read-only, computed by the reviews app)",
            {"fields": ("average_rating", "review_count")},
        ),
        ("Specs (JSON)", {"fields": ("specs",)}),
        ("Metadata", {"fields": ("search_document", "created_at", "updated_at")}),
    )


@admin.register(Brand)
class BrandAdmin(admin.ModelAdmin):
    list_display = ["name", "slug", "is_active"]
    search_fields = ["name", "slug"]
    prepopulated_fields = {"slug": ("name",)}


@admin.register(AttributeDefinition)
class AttributeDefinitionAdmin(admin.ModelAdmin):
    list_display = ["name", "code", "data_type", "is_variant_defining", "is_filterable"]
    filter_horizontal = ["categories"]


@admin.register(AttributeValue)
class AttributeValueAdmin(admin.ModelAdmin):
    list_display = ["value", "attribute_definition"]
    list_filter = ["attribute_definition"]
