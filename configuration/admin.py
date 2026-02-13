from django.contrib import admin
from django.contrib.admin.decorators import register
from .models import VisionCapabilityCategory, VisionCapability, CameraConfiguration, ReportingPreferences


# ---------------------------------------------------------------------
# Vision Capability Category
# ---------------------------------------------------------------------
@register(VisionCapabilityCategory)
class VisionCapabilityCategoryAdmin(admin.ModelAdmin):
    list_display = ('name', 'slug', 'order', 'is_active', 'created_at', 'updated_at')
    list_filter = ('is_active', 'created_at')
    search_fields = ('name', 'slug', 'description')
    prepopulated_fields = {'slug': ('name',)}
    ordering = ('order', 'name')
    readonly_fields = ('created_at', 'updated_at')
    fieldsets = (
        ('Basic Information', {'fields': ('name', 'slug', 'description', 'icon')}),
        ('Settings', {'fields': ('order', 'is_active')}),
        ('Timestamps', {'fields': ('created_at', 'updated_at'), 'classes': ('collapse',)}),
    )


# ---------------------------------------------------------------------
# Vision Capability
# ---------------------------------------------------------------------
@register(VisionCapability)
class VisionCapabilityAdmin(admin.ModelAdmin):
    list_display = ('name', 'company', 'category', 'is_enabled', 'is_recommended', 'order', 'created_at')
    list_filter = ('is_enabled', 'is_recommended', 'category', 'company', 'created_at')
    search_fields = ('name', 'slug', 'description', 'short_description')
    raw_id_fields = ('company', 'category')
    prepopulated_fields = {'slug': ('name',)}
    ordering = ('order', 'name')
    readonly_fields = ('created_at', 'updated_at')
    fieldsets = (
        ('Basic Information', {'fields': ('company', 'category', 'name', 'slug', 'description', 'short_description')}),
        ('Media', {'fields': ('image', 'video_url')}),
        ('Settings', {'fields': ('is_enabled', 'is_recommended', 'order')}),
        ('Additional Data', {'fields': ('tags', 'metadata'), 'classes': ('collapse',)}),
        ('Timestamps', {'fields': ('created_at', 'updated_at'), 'classes': ('collapse',)}),
    )


# ---------------------------------------------------------------------
# Camera Configuration
# ---------------------------------------------------------------------
@register(CameraConfiguration)
class CameraConfigurationAdmin(admin.ModelAdmin):
    list_display = ('company', 'liveness_threshold', 'resolution', 'frame_rate', 'alert_method', 'alert_trigger_delay', 'updated_at')
    list_filter = ('resolution', 'frame_rate', 'alert_method', 'alert_trigger_delay')
    search_fields = ('company__name',)
    raw_id_fields = ('company',)
    readonly_fields = ('created_at', 'updated_at')
    fieldsets = (
        ('Company', {'fields': ('company',)}),
        ('Camera Settings', {'fields': ('liveness_threshold', 'resolution', 'frame_rate')}),
        ('Alert Settings', {'fields': ('alert_method', 'alert_trigger_delay', 'custom_delay_seconds')}),
        ('Timestamps', {'fields': ('created_at', 'updated_at'), 'classes': ('collapse',)}),
    )


# ---------------------------------------------------------------------
# Reporting Preferences
# ---------------------------------------------------------------------
@register(ReportingPreferences)
class ReportingPreferencesAdmin(admin.ModelAdmin):
    list_display = ('company', 'report_view_mode', 'data_refresh_interval', 'export_format', 'updated_at')
    list_filter = ('report_view_mode', 'data_refresh_interval', 'export_format')
    search_fields = ('company__name',)
    raw_id_fields = ('company',)
    readonly_fields = ('created_at', 'updated_at')
    fieldsets = (
        ('Company', {'fields': ('company',)}),
        ('Report Settings', {'fields': ('report_view_mode', 'data_refresh_interval', 'export_format')}),
        ('Timestamps', {'fields': ('created_at', 'updated_at'), 'classes': ('collapse',)}),
    )
