from django.contrib import admin
from django.contrib.auth.admin import UserAdmin

from .models import User

UserAdmin.fieldsets = UserAdmin.fieldsets + (
    ('Appa profile', {'fields': ('role', 'phone', 'is_available')}),
)

admin.site.register(User, UserAdmin)
