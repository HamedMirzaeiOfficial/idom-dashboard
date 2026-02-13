from django.contrib import admin
from .models import (
    ReportCategory, Report, ReportFilter,
    ReportExecution, ReportTemplate, ReportSchedule
)


@admin.register(ReportCategory)
class ReportCategoryAdmin(admin.ModelAdmin):
    list_display = ('name', 'category_type', 'company', 'order', 'is_active')
    list_filter = ('company', 'category_type', 'is_active')
    search_fields = ('name', 'description')
    ordering = ('order', 'category_type')
    raw_id_fields = ('company',)
    readonly_fields = ('created_at', 'updated_at')


@admin.register(Report)
class ReportAdmin(admin.ModelAdmin):
    list_display = ('report_id', 'name', 'company', 'category', 'report_type', 'is_active', 'order')
    list_filter = ('company', 'category', 'report_type', 'is_active')
    search_fields = ('report_id', 'name', 'description')
    ordering = ('category', 'order', 'name')
    raw_id_fields = ('company', 'category')
    readonly_fields = ('created_at', 'updated_at')


@admin.register(ReportFilter)
class ReportFilterAdmin(admin.ModelAdmin):
    list_display = ('filter_type', 'report', 'company', 'order', 'is_active')
    list_filter = ('filter_type', 'is_active')
    ordering = ('order',)
    raw_id_fields = ('company', 'report')
    readonly_fields = ('created_at', 'updated_at')


@admin.register(ReportExecution)
class ReportExecutionAdmin(admin.ModelAdmin):
    list_display = ('report', 'company', 'user', 'status', 'execution_time', 'created_at')
    list_filter = ('status', 'company')
    search_fields = ('report__name', 'error_message')
    ordering = ('-created_at',)
    raw_id_fields = ('company', 'report', 'user')
    readonly_fields = (
        'status', 'parameters', 'result_data', 'execution_time',
        'started_at', 'completed_at', 'created_at', 'updated_at'
    )


@admin.register(ReportTemplate)
class ReportTemplateAdmin(admin.ModelAdmin):
    list_display = ('name', 'report', 'company', 'template_type', 'is_default', 'is_active')
    list_filter = ('template_type', 'is_default', 'is_active')
    search_fields = ('name',)
    raw_id_fields = ('company', 'report')
    readonly_fields = ('created_at', 'updated_at')


@admin.register(ReportSchedule)
class ReportScheduleAdmin(admin.ModelAdmin):
    list_display = ('name', 'report', 'company', 'schedule_type', 'next_run_at', 'is_active')
    list_filter = ('schedule_type', 'is_active')
    search_fields = ('name',)
    ordering = ('next_run_at',)
    raw_id_fields = ('company', 'report')
    readonly_fields = ('last_run_at', 'created_at', 'updated_at')
