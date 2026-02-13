from django.contrib import admin
from django.contrib.admin.decorators import register

from .models import (
    Company,
    CompanyOwner,
    Employee,
    CompanyUser,
    Team,
    Site,
)

# ---------------------------------------------------------------------
# Company
# ---------------------------------------------------------------------
@register(Company)
class CompanyAdmin(admin.ModelAdmin):
    list_display = (
        'name',
        'slug',
        'database_name',
        'owner',
        'is_active',
        'created_at',
    )

    list_filter = (
        'is_active',
        'created_at',
    )

    search_fields = (
        'name',
        'slug',
        'email',
        'phone',
    )

    ordering = ('name',)
    readonly_fields = ('created_at', 'updated_at')

    prepopulated_fields = {
        'slug': ('name',)
    }


# ---------------------------------------------------------------------
# Company Owner
# ---------------------------------------------------------------------
@register(CompanyOwner)
class CompanyOwnerAdmin(admin.ModelAdmin):
    list_display = (
        'company',
        'user',
        'created_at',
    )

    search_fields = (
        'company__name',
        'user__username',
        'user__first_name',
        'user__last_name',
    )

    readonly_fields = ('created_at',)


# ---------------------------------------------------------------------
# Employee
# ---------------------------------------------------------------------
@register(Employee)
class EmployeeAdmin(admin.ModelAdmin):
    list_display = (
        'employee_code',
        'full_name',
        'company',
        'department',
        'designation',
        'status',
        'date_of_joining',
    )

    list_filter = (
        'company',
        'status',
        'department',
        'designation',
        'date_of_joining',
    )

    search_fields = (
        'employee_code',
        'first_name',
        'last_name',
        'email',
        'phone_number',
        'national_id',
    )

    ordering = ('last_name', 'first_name')
    readonly_fields = ('employee_code', 'created_at', 'updated_at')

    fieldsets = (
        ('Basic Information', {
            'fields': (
                'company',
                'user',
                'employee_code',
                'employee_doc_no',
                'status',
            )
        }),
        ('Personal Information', {
            'fields': (
                'first_name',
                'last_name',
                'gender',
                'date_of_birth',
                'nationality',
                'marital_status',
                'religion',
                'blood_group',
                'photo',
            )
        }),
        ('Contact Information', {
            'fields': (
                'email',
                'phone_number',
                'address',
            )
        }),
        ('Job Information', {
            'fields': (
                'department',
                'designation',
                'job_category',
                'grade',
                'division',
                'team',
                'site',
                'reporting_to',
                'reporting_manager',
            )
        }),
        ('Contract & Dates', {
            'fields': (
                'contract_type',
                'date_of_joining',
                'training_months',
                'probation_start_on',
                'probation_months',
                'confirmation_date',
                'notice_period_months',
            )
        }),
        ('Additional', {
            'fields': (
                'notes',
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
# Company User
# ---------------------------------------------------------------------
@register(CompanyUser)
class CompanyUserAdmin(admin.ModelAdmin):
    list_display = (
        'company',
        'user',
        'role',
        'is_active',
        'created_at',
    )

    list_filter = (
        'company',
        'role',
        'is_active',
    )

    search_fields = (
        'company__name',
        'user__username',
        'user__first_name',
        'user__last_name',
    )

    ordering = ('company', 'role')
    readonly_fields = ('created_at', 'updated_at')


# ---------------------------------------------------------------------
# Team
# ---------------------------------------------------------------------
@register(Team)
class TeamAdmin(admin.ModelAdmin):
    list_display = (
        'name',
        'code',
        'company',
        'manager',
        'is_active',
        'created_at',
    )

    list_filter = (
        'company',
        'is_active',
    )

    search_fields = (
        'name',
        'code',
        'company__name',
    )

    ordering = ('company', 'name')
    readonly_fields = ('created_at', 'updated_at')


# ---------------------------------------------------------------------
# Site
# ---------------------------------------------------------------------
@register(Site)
class SiteAdmin(admin.ModelAdmin):
    list_display = (
        'name',
        'code',
        'company',
        'is_active',
        'created_at',
    )

    list_filter = (
        'company',
        'is_active',
    )

    search_fields = (
        'name',
        'code',
        'company__name',
        'address',
    )

    ordering = ('company', 'name')
    readonly_fields = ('created_at', 'updated_at')
