from django.contrib import admin
from django.contrib.admin.decorators import register
from django.contrib.auth.admin import UserAdmin as AbstractUserAdmin
from .models import *
from django.contrib.auth.models import Group
from orders.models import Address


# ----------------------------- Unregister Group ---------------------------
admin.site.unregister(Group)


# ----------------------------- Address ---------------------------
class AddressInline(admin.TabularInline):
    model = Address

# ----------------------------- User ---------------------------------------
@register(User)
class UserAdmin(AbstractUserAdmin):
    list_display = ('first_name', 'last_name', 'phone', 'email', 'username', \
                    'valid_phone', 'valid_email', 'get_date_joined', \
                    'is_active', 'factor_access', 'is_staff', 'is_author', 'is_manager', 'is_superuser'
                    )

    list_filter = ('is_active', 'is_superuser', 'is_manager', 'is_author', 'valid_phone', 'valid_email')
    search_fields = ('username', 'first_name', 'last_name', 'email', 'phone')
    readonly_fields = ('get_date_joined', 'get_last_update', 'get_last_login')
    list_display_links = ('first_name', 'last_name', 'phone')
    ordering = ('-is_superuser', '-is_manager', '-is_staff', '-is_author', '-date_joined')
    inlines = [AddressInline, ]

    fieldsets = (
        ('اطلاعات ورود', {
            'fields': ('username', 'password')
        }),

        ('اطلاعات شخصی', {
            'fields': ('first_name', 'last_name', 'gender', 'phone', 'email', 'avatar')
        }),

        ('احراز هویت‌ها', {
            'fields': ('valid_phone', 'valid_email')
        }),

        ('دسترسی‌ها', {
            'fields': (
                'is_active',
                'is_staff',
                'is_author',
                'factor_access',
                'is_manager',
                'is_superuser',
                'user_permissions',
            )
        }),

        ('تاریخ‌های مهم', {
            'fields': ('get_date_joined', 'get_last_update', 'get_last_login')
        })
    )

    add_fieldsets = (
        ('اطلاعات ورود', {
            'fields': ('username', 'password1', 'password2')
        }),

        ('اطلاعات شخصی', {
            'fields': ('first_name', 'last_name', 'gender', 'phone', 'email', 'avatar')
        }),

        ('دسترسی‌ها', {
            'fields': (
                'is_active',
                'is_staff',
                'is_author',
                'factor_access',
                'is_manager',
                'is_superuser',
                'user_permissions',
            )
        })
    )


# ----------------------------- Verify Code ---------------------------------------
@register(VerifyCode)
class VerifyCodeAdmin(admin.ModelAdmin):
    list_display = ("user", "subject", "code", "attempts", "status", "get_created_at")
    list_filter = ("user", "status", "subject", "created_at")
    search_fields = ("code",)
    readonly_fields = ('code',)