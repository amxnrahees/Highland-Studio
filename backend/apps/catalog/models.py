import uuid

from django.core.validators import MinValueValidator
from django.db import models
from django.utils.text import slugify

from apps.categories.models import Category


class Brand(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    name = models.CharField(max_length=150, unique=True)
    slug = models.SlugField(max_length=180, unique=True, blank=True)
    logo = models.ImageField(upload_to="brands/", null=True, blank=True)
    description = models.TextField(blank=True)
    is_active = models.BooleanField(default=True)

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = "catalog_brand"

    def __str__(self) -> str:
        return self.name

    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = slugify(self.name)
        super().save(*args, **kwargs)


class AttributeDefinition(models.Model):
    DATA_TYPE_CHOICES = [
        ("choice", "Choice (predefined values)"),
        ("text", "Free text"),
        ("number", "Number"),
        ("boolean", "Boolean"),
    ]

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    name = models.CharField(max_length=100)
    code = models.SlugField(
        max_length=100, unique=True, help_text="Stable machine key, e.g. 'color'"
    )
    data_type = models.CharField(
        max_length=10, choices=DATA_TYPE_CHOICES, default="choice"
    )

    is_variant_defining = models.BooleanField(default=True)
    is_filterable = models.BooleanField(default=True)

    categories = models.ManyToManyField(
        Category,
        related_name="attribute_definitions",
        blank=True,
        help_text="Which categories this attribute applies to (e.g. Color applies broadly, "
        "'Strap Material' applies only under Watches).",
    )

    class Meta:
        db_table = "catalog_attribute_definition"

    def __str__(self) -> str:
        return self.name


class AttributeValue(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    attribute_definition = models.ForeignKey(
        AttributeDefinition, on_delete=models.CASCADE, related_name="values"
    )
    value = models.CharField(max_length=150)
    display_order = models.PositiveIntegerField(default=0)

    class Meta:
        db_table = "catalog_attribute_value"
        constraints = [
            models.UniqueConstraint(
                fields=["attribute_definition", "value"],
                name="unique_value_per_attribute_definition",
            ),
        ]
        indexes = [
            models.Index(fields=["attribute_definition"]),
        ]

    def __str__(self) -> str:
        return f"{self.attribute_definition.name}: {self.value}"


class Product(models.Model):
    STATUS_CHOICES = [
        ("draft", "Draft"),
        ("active", "Active"),
        ("archived", "Archived"),
    ]
    GENDER_CHOICES = [
        ("men", "Men"),
        ("women", "Women"),
        ("unisex", "Unisex"),
    ]

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    name = models.CharField(max_length=255)
    slug = models.SlugField(max_length=280, unique=True, blank=True)
    description = models.TextField(blank=True)
    short_description = models.CharField(max_length=500, blank=True)

    brand = models.ForeignKey(Brand, on_delete=models.PROTECT, related_name="products")
    category = models.ForeignKey(
        Category, on_delete=models.PROTECT, related_name="products"
    )
    gender = models.CharField(max_length=10, choices=GENDER_CHOICES, default="unisex")
    product_type = models.CharField(
        max_length=100,
        help_text="Coarse type used for attribute-applicability and filtering, e.g. 'tshirt', 'sunglasses'.",
    )

    base_price = models.DecimalField(
        max_digits=10, decimal_places=2, validators=[MinValueValidator(0)]
    )
    sale_price = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        null=True,
        blank=True,
        validators=[MinValueValidator(0)],
    )
    cost_price = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        null=True,
        blank=True,
        validators=[MinValueValidator(0)],
        help_text="Internal only — never serialized to customer-facing API.",
    )
    tax_class = models.CharField(max_length=50, default="standard")

    status = models.CharField(max_length=10, choices=STATUS_CHOICES, default="draft")
    is_featured = models.BooleanField(default=False)
    is_new_arrival = models.BooleanField(default=False)
    is_bestseller = models.BooleanField(default=False)

    average_rating = models.DecimalField(max_digits=3, decimal_places=2, default=0)
    review_count = models.PositiveIntegerField(default=0)

    tags = models.JSONField(
        default=list,
        blank=True,
        help_text="List of tag strings for loose categorization/search.",
    )

    specs = models.JSONField(default=dict, blank=True)

    seo_title = models.CharField(max_length=255, blank=True)
    seo_description = models.TextField(blank=True)
    seo_keywords = models.CharField(max_length=500, blank=True)

    search_document = models.TextField(blank=True, editable=False)

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = "catalog_product"
        indexes = [
            models.Index(fields=["category", "gender", "status"]),
            models.Index(fields=["brand"]),
            models.Index(fields=["slug"]),
            models.Index(fields=["is_featured", "status"]),
            models.Index(fields=["is_new_arrival", "status"]),
            models.Index(fields=["is_bestseller", "status"]),
        ]
        constraints = [
            models.CheckConstraint(
                condition=models.Q(sale_price__isnull=True)
                | models.Q(sale_price__lte=models.F("base_price")),
                name="sale_price_not_greater_than_base_price",
            ),
        ]

    def __str__(self) -> str:
        return self.name

    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = slugify(self.name)
        super().save(*args, **kwargs)

    @property
    def effective_price(self):
        return self.sale_price if self.sale_price is not None else self.base_price


class ProductVariant(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    product = models.ForeignKey(
        Product, on_delete=models.CASCADE, related_name="variants"
    )
    sku = models.CharField(max_length=100, unique=True, db_index=True)
    barcode = models.CharField(max_length=100, blank=True)

    price_override = models.DecimalField(
        max_digits=10, decimal_places=2, null=True, blank=True
    )

    is_active = models.BooleanField(default=True)

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = "catalog_product_variant"
        indexes = [
            models.Index(fields=["product"]),
            models.Index(fields=["sku"]),
        ]

    def __str__(self) -> str:
        return self.sku

    @property
    def effective_price(self):
        if self.price_override is not None:
            return self.price_override
        return self.product.effective_price


class VariantAttributeValue(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    variant = models.ForeignKey(
        ProductVariant, on_delete=models.CASCADE, related_name="attribute_values"
    )
    attribute_value = models.ForeignKey(
        AttributeValue, on_delete=models.PROTECT, related_name="variant_links"
    )

    class Meta:
        db_table = "catalog_variant_attribute_value"
        constraints = [
            models.UniqueConstraint(
                fields=["variant", "attribute_value"],
                name="unique_variant_attribute_value",
            ),
        ]
        indexes = [
            models.Index(fields=["variant"]),
            models.Index(fields=["attribute_value"]),
        ]

    def __str__(self) -> str:
        return f"{self.variant.sku} -> {self.attribute_value}"


class ProductImage(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    product = models.ForeignKey(
        Product, on_delete=models.CASCADE, related_name="images"
    )
    variant = models.ForeignKey(
        ProductVariant,
        on_delete=models.CASCADE,
        related_name="images",
        null=True,
        blank=True,
        help_text="Set when an image is specific to one variant (e.g. a color option).",
    )
    image = models.ImageField(upload_to="products/")
    alt_text = models.CharField(max_length=255, blank=True)
    display_order = models.PositiveIntegerField(default=0)
    is_primary = models.BooleanField(default=False)

    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = "catalog_product_image"
        indexes = [
            models.Index(fields=["product"]),
            models.Index(fields=["variant"]),
        ]
        constraints = [
            models.UniqueConstraint(
                fields=["product"],
                condition=models.Q(is_primary=True, variant__isnull=True),
                name="unique_primary_image_per_product",
            ),
        ]

    def __str__(self) -> str:
        return f"Image<{self.product.name}>"
