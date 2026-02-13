from django.contrib import admin
from django.contrib.admin.decorators import register
from .models import Event, ExceptionRequest, EventAssignment, EventNote, EventFilter


# ---------------------------------------------------------------------
# Event
# ---------------------------------------------------------------------
@register(Event)
class EventAdmin(admin.ModelAdmin):
    list_display = ('title', 'company', 'event_type', 'status', 'severity', 'start_date', 'end_date', 'location', 'created_at')
    list_filter = ('event_type', 'status', 'severity', 'company', 'start_date', 'created_at')
    search_fields = ('title', 'description', 'location', 'company__name', 'employee__first_name', 'employee__last_name')
    raw_id_fields = ('company', 'camera', 'employee', 'created_by', 'resolved_by')
    filter_horizontal = ('attendees',)
    date_hierarchy = 'start_date'
    ordering = ('-start_date',)
    readonly_fields = ('created_at', 'updated_at')
    fieldsets = (
        ('Basic Information', {'fields': ('company', 'title', 'description', 'event_type', 'location')}),
        ('Date & Time', {'fields': ('start_date', 'end_date')}),
        ('Status & Severity', {'fields': ('status', 'severity')}),
        ('Related Objects', {'fields': ('camera', 'employee', 'attendees')}),
        ('Media', {'fields': ('video_url', 'thumbnail_url', 'image_url')}),
        ('Resolution', {'fields': ('resolved_at', 'resolved_by')}),
        ('Metadata', {'fields': ('created_by', 'created_at', 'updated_at')}),
    )


# ---------------------------------------------------------------------
# Exception Request
# ---------------------------------------------------------------------
@register(ExceptionRequest)
class ExceptionRequestAdmin(admin.ModelAdmin):
    list_display = ('employee', 'company', 'exception_type', 'request_date', 'status', 'requested_by', 'approved_by', 'created_at')
    list_filter = ('exception_type', 'status', 'company', 'request_date', 'created_at')
    search_fields = ('employee__first_name', 'employee__last_name', 'employee__employee_code', 'reason', 'company__name')
    raw_id_fields = ('company', 'employee', 'requested_by', 'approved_by')
    date_hierarchy = 'request_date'
    ordering = ('-created_at',)
    readonly_fields = ('created_at', 'updated_at')
    fieldsets = (
        ('Request Information', {'fields': ('company', 'employee', 'exception_type', 'request_date')}),
        ('Time Details', {'fields': ('start_time', 'end_time')}),
        ('Request Details', {'fields': ('reason', 'status')}),
        ('Approval', {'fields': ('requested_by', 'approved_by', 'approval_notes')}),
        ('Timestamps', {'fields': ('created_at', 'updated_at'), 'classes': ('collapse',)}),
    )


# ---------------------------------------------------------------------
# Event Assignment
# ---------------------------------------------------------------------
@register(EventAssignment)
class EventAssignmentAdmin(admin.ModelAdmin):
    list_display = ('event', 'company', 'assignment_type', 'assigned_to', 'assigned_by', 'is_active', 'assigned_at')
    list_filter = ('assignment_type', 'is_active', 'company', 'assigned_at')
    search_fields = ('event__title', 'company__name', 'assigned_to__user__username', 'assigned_by__user__username')
    raw_id_fields = ('company', 'event', 'assigned_to', 'assigned_by')
    ordering = ('-assigned_at',)
    readonly_fields = ('assigned_at', 'created_at', 'updated_at')
    fieldsets = (
        ('Assignment Information', {'fields': ('company', 'event', 'assignment_type')}),
        ('Assignment Details', {'fields': ('assigned_to', 'assigned_by', 'is_active')}),
        ('Timestamps', {'fields': ('assigned_at', 'created_at', 'updated_at'), 'classes': ('collapse',)}),
    )


# ---------------------------------------------------------------------
# Event Note
# ---------------------------------------------------------------------
@register(EventNote)
class EventNoteAdmin(admin.ModelAdmin):
    list_display = ('event', 'company', 'created_by', 'is_internal', 'created_at')
    list_filter = ('is_internal', 'company', 'created_at')
    search_fields = ('event__title', 'note_text', 'company__name', 'created_by__user__username')
    raw_id_fields = ('company', 'event', 'created_by')
    ordering = ('-created_at',)
    readonly_fields = ('created_at', 'updated_at')
    fieldsets = (
        ('Note Information', {'fields': ('company', 'event', 'note_text', 'is_internal')}),
        ('Metadata', {'fields': ('created_by', 'created_at', 'updated_at')}),
    )


# ---------------------------------------------------------------------
# Event Filter
# ---------------------------------------------------------------------
@register(EventFilter)
class EventFilterAdmin(admin.ModelAdmin):
    list_display = ('filter_name', 'company', 'event_type', 'status', 'severity', 'is_saved', 'created_by', 'created_at')
    list_filter = ('event_type', 'status', 'severity', 'is_saved', 'company', 'created_at')
    search_fields = ('filter_name', 'location', 'company__name', 'created_by__user__username')
    raw_id_fields = ('company', 'camera', 'created_by')
    date_hierarchy = 'created_at'
    ordering = ('-created_at',)
    readonly_fields = ('created_at', 'updated_at')
    fieldsets = (
        ('Filter Information', {'fields': ('company', 'filter_name', 'is_saved', 'sort_by')}),
        ('Filter Criteria', {'fields': ('event_type', 'status', 'severity', 'location', 'camera')}),
        ('Date Range', {'fields': ('date_from', 'date_to')}),
        ('Metadata', {'fields': ('created_by', 'created_at', 'updated_at')}),
    )
