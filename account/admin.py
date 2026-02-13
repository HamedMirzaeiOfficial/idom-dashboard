from django.contrib import admin
from django.contrib.admin.decorators import register
from django.contrib.auth.admin import UserAdmin as AbstractUserAdmin
from django.contrib.auth.models import Group

from .models import (
    User,
    VerificationCode,
    RoleMaster,
    UserMaster,
    UserPermission,
    UserConfiguration,
)

# ---------------------------------------------------------------------
# Unregister default Group
# ---------------------------------------------------------------------
admin.site.unregister(Group)

# ---------------------------------------------------------------------
# User (Custom Django Auth User)
# ---------------------------------------------------------------------
@register(User)
class UserAdmin(AbstractUserAdmin):
    list_display = (
        'first_name', 'last_name', 'phone', 'email', 'username',
        'valid_phone', 'valid_email',
        'date_joined', 'is_active', 'is_staff', 'is_superuser'
    )

    list_filter = (
        'is_active', 'is_superuser', 'is_staff',
        'valid_phone', 'valid_email'
    )

    search_fields = (
        'username', 'first_name', 'last_name', 'email', 'phone'
    )

    ordering = ('-is_superuser', '-is_staff', '-date_joined')

    readonly_fields = (
        'date_joined', 'last_update', 'last_login'
    )

    list_display_links = (
        'first_name', 'last_name', 'phone'
    )

    fieldsets = (
        ('Authentication', {
            'fields': ('username', 'password')
        }),
        ('Personal Info', {
            'fields': (
                'first_name', 'last_name', 'gender',
                'phone', 'email', 'profile_image'
            )
        }),
        ('Verification', {
            'fields': ('valid_phone', 'valid_email')
        }),
        ('Permissions', {
            'fields': (
                'is_active',
                'is_staff',
                'is_superuser',
                'user_permissions',
            )
        }),
        ('Important Dates', {
            'fields': (
                'date_joined',
                'last_update',
                'last_login',
            )
        }),
    )

    add_fieldsets = (
        ('Authentication', {
            'fields': ('username', 'password1', 'password2')
        }),
        ('Personal Info', {
            'fields': (
                'first_name', 'last_name',
                'gender', 'phone', 'email', 'profile_image'
            )
        }),
        ('Permissions', {
            'fields': (
                'is_active',
                'is_staff',
                'is_superuser',
                'user_permissions',
            )
        }),
    )


# ---------------------------------------------------------------------
# Verification Code
# ---------------------------------------------------------------------
@register(VerificationCode)
class VerificationCodeAdmin(admin.ModelAdmin):
    list_display = (
        'user', 'subject', 'code',
        'attempts', 'status', 'created_at'
    )

    list_filter = (
        'subject', 'status', 'created_at'
    )

    search_fields = ('code',)
    readonly_fields = ('code',)


# ---------------------------------------------------------------------
# Role Master
# ---------------------------------------------------------------------
@register(RoleMaster)
class RoleMasterAdmin(admin.ModelAdmin):
    list_display = (
        'name', 'role_type', 'company',
        'is_active', 'created_at'
    )

    list_filter = (
        'company', 'role_type', 'is_active'
    )

    search_fields = ('name', 'description')
    ordering = ('company', 'name')

    readonly_fields = (
        'created_at', 'updated_at'
    )


# ---------------------------------------------------------------------
# User Master (ERP User)
# ---------------------------------------------------------------------
@register(UserMaster)
class UserMasterAdmin(admin.ModelAdmin):
    list_display = (
        'code', 'login_id', 'full_name',
        'company', 'role_erp', 'role_addin_app',
        'is_active', 'is_stop_inactive'
    )

    list_filter = (
        'company',
        'is_active',
        'is_stop_inactive',
        'role_erp',
        'role_addin_app',
    )

    search_fields = (
        'code', 'login_id',
        'full_name', 'email'
    )

    ordering = ('company', 'code')

    readonly_fields = (
        'created_at', 'updated_at'
    )

    fieldsets = (
        ('Basic Information', {
            'fields': (
                'company',
                'code',
                'login_id',
                'full_name',
                'arabic_name',
                'short_name',
                'email',
                'designation',
                'photo',
            )
        }),
        ('Roles', {
            'fields': (
                'role_erp',
                'role_addin_app',
            )
        }),
        ('Employee Mapping', {
            'fields': ('employee',)
        }),
        ('Security & Status', {
            'fields': (
                'is_active',
                'is_stop_inactive',
                'must_change_password_next_login',
                'cannot_change_password',
                'password_expires',
                'enforce_strong_passwords',
            )
        }),
        ('Passwords', {
            'fields': (
                'login_password',
                'document_password',
            )
        }),
        ('Audit', {
            'fields': (
                'posted_by',
                'user_created_date',
            )
        }),
        ('Timestamps', {
            'fields': (
                'created_at',
                'updated_at',
            )
        }),
    )


# ---------------------------------------------------------------------
# User Permission
# ---------------------------------------------------------------------
@register(UserPermission)
class UserPermissionAdmin(admin.ModelAdmin):
    list_display = (
        'user',
        'can_add',
        'can_edit',
        'can_delete',
        'can_print',
        'can_approve',
        'can_view_results',
    )

    list_filter = (
        'can_add',
        'can_edit',
        'can_delete',
        'can_print',
        'can_approve',
        'can_view_results',
    )

    search_fields = (
        'user__full_name',
        'user__login_id',
    )

    readonly_fields = (
        'created_at',
        'updated_at',
    )


# ---------------------------------------------------------------------
# User Configuration
# ---------------------------------------------------------------------
@register(UserConfiguration)
class UserConfigurationAdmin(admin.ModelAdmin):
    list_display = (
        'user',
        'window_layout',
        'ui_culture',
        'theme',
        'rows_in_list',
    )

    list_filter = (
        'window_layout',
        'ui_culture',
        'theme',
    )

    search_fields = (
        'user__full_name',
        'user__login_id',
    )

    readonly_fields = (
        'created_at',
        'updated_at',
    )
