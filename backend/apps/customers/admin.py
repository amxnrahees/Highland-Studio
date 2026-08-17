from django.contrib import admin

from .models import Address, CustomerProfile

# Registered models
admin.site.register(CustomerProfile)
admin.site.register(Address)
