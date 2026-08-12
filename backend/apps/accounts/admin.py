from django.contrib import admin
from django.contrib.auth.admin import UserAdmin as BaseUserAdmin
from .models import User


@admin.register(User)
class UserAdmin(BaseUserAdmin):
    list_display = ['email', 'full_name', 'role', 'department', 'is_active', 'date_joined']
    list_filter = ['role', 'is_active', 'department']
    search_fields = ['email', 'first_name', 'last_name', 'username']
    ordering = ['email']

    fieldsets = BaseUserAdmin.fieldsets + (
        ('Profile', {'fields': ('role', 'avatar', 'bio', 'department', 'phone')}),
    )

    add_fieldsets = BaseUserAdmin.add_fieldsets + (
        ('Profile', {'fields': ('email', 'first_name', 'last_name', 'role', 'department')}),
    )
