from django.db.models.signals import post_save
from django.dispatch import receiver

from apps.accounts.models import User

from .models import CustomerProfile


@receiver(post_save, sender=User)
def create_customer_profile(sender, instance, **kwargs):
    if (
        instance.is_email_verified
        and not instance.is_staff
        and not instance.is_superuser
    ):
        CustomerProfile.objects.get_or_create(user=instance)
