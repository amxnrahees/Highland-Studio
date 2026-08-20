from rest_framework import serializers

from .models import Category


class CategorySerializer(serializers.ModelSerializer):
    class Meta:
        model = Category
        fields = ["id", "name", "slug", "gender", "parent", "display_order"]


class CategoryTreeSerializer(serializers.ModelSerializer):
    children = serializers.SerializerMethodField()

    class Meta:
        model = Category
        fields = ["id", "name", "slug", "gender", "display_order", "children"]

    def get_children(self, obj):
        children = obj.children.filter(is_active=True).order_by("display_order", "name")
        return CategoryTreeSerializer(children, many=True).data
