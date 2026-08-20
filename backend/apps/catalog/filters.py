import django_filters
from django.db.models import F, Q

from .models import Product


class ProductFilter(django_filters.FilterSet):
    category = django_filters.CharFilter(field_name="category__slug")
    brand = django_filters.CharFilter(field_name="brand__slug")
    gender = django_filters.ChoiceFilter(choices=Product.GENDER_CHOICES)

    min_price = django_filters.NumberFilter(method="filter_min_price")
    max_price = django_filters.NumberFilter(method="filter_max_price")

    color = django_filters.CharFilter(method="filter_by_attribute", field_name="color")
    size = django_filters.CharFilter(method="filter_by_attribute", field_name="size")

    in_stock = django_filters.BooleanFilter(method="filter_in_stock")
    is_featured = django_filters.BooleanFilter()
    is_new_arrival = django_filters.BooleanFilter()
    is_bestseller = django_filters.BooleanFilter()

    class Meta:
        model = Product
        fields = [
            "category",
            "brand",
            "gender",
            "min_price",
            "max_price",
            "color",
            "size",
            "in_stock",
            "is_featured",
            "is_new_arrival",
            "is_bestseller",
        ]

    def filter_min_price(self, queryset, name, value):
        return queryset.filter(
            Q(sale_price__isnull=False, sale_price__gte=value)
            | Q(sale_price__isnull=True, base_price__gte=value)
        )

    def filter_max_price(self, queryset, name, value):
        return queryset.filter(
            Q(sale_price__isnull=False, sale_price__lte=value)
            | Q(sale_price__isnull=True, base_price__lte=value)
        )

    def filter_by_attribute(self, queryset, name, value):
        return queryset.filter(
            variants__attribute_values__attribute_value__attribute_definition__code=name,
            variants__attribute_values__attribute_value__value__iexact=value,
        ).distinct()

    def filter_in_stock(self, queryset, name, value):
        stock_q = Q(
            variants__inventory__quantity_on_hand__gt=F(
                "variants__inventory__quantity_reserved"
            )
        )
        if value:
            return queryset.filter(stock_q).distinct()
        return queryset.exclude(stock_q).distinct()
