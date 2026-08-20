from django.core.cache import cache
from django.db.models.signals import post_delete, post_save
from django.dispatch import receiver

from common.constants.products import CATEGORY_TREE_CACHE_KEY

from .models import Category


@receiver([post_save, post_delete], sender=Category)
def invalidate_category_tree_cache(sender, **kwargs):
    cache.delete(CATEGORY_TREE_CACHE_KEY)
