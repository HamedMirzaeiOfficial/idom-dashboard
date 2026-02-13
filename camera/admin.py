from django.contrib import admin
from .models import (
    Camera,
    NVR,
    CameraSettings,
    CameraPreset,
    CameraStatus,
    CameraIssue,
    CameraConnectionSummary,
    SiteCameraDistribution,
    AbnormalBehavior,
    AbnormalBehaviorSummary,
    EmployeeAbnormality,
    AbnormalitySummary,
    VideoSettings,
    PhotoApproval,
    PhotoApprovalSummary,
)

# --------------------------------------------------
# Camera
# --------------------------------------------------
@admin.register(Camera)
class CameraAdmin(admin.ModelAdmin):
    list_display = (
        'name', 'camera_id', 'company',
        'camera_type', 'status',
        'is_recording', 'is_enabled', 'last_seen'
    )
    list_filter = ('status', 'camera_type', 'is_enabled', 'company')
    search_fields = ('name', 'camera_id', 'ip_address', 'location')
    raw_id_fields = ('company', 'nvr')
    ordering = ('name',)


# --------------------------------------------------
# NVR
# --------------------------------------------------
@admin.register(NVR)
class NVRAdmin(admin.ModelAdmin):
    list_display = (
        'name', 'company', 'model',
        'status', 'connection_method',
        'total_channels', 'connected_cameras_count'
    )
    list_filter = ('status', 'connection_method', 'company')
    search_fields = ('name', 'model', 'ip_address', 'serial_number')
    raw_id_fields = ('company',)


# --------------------------------------------------
# Camera Settings
# --------------------------------------------------
@admin.register(CameraSettings)
class CameraSettingsAdmin(admin.ModelAdmin):
    list_display = (
        'camera', 'resolution',
        'frame_rate', 'quality',
        'motion_detection', 'recording_enabled', 'is_default'
    )
    list_filter = ('resolution', 'frame_rate', 'quality', 'is_default')
    raw_id_fields = ('company', 'camera')


# --------------------------------------------------
# Camera Preset
# --------------------------------------------------
@admin.register(CameraPreset)
class CameraPresetAdmin(admin.ModelAdmin):
    list_display = (
        'name', 'company',
        'resolution', 'frame_rate',
        'quality', 'is_default', 'is_shared'
    )
    list_filter = ('is_default', 'is_shared', 'company')
    search_fields = ('name',)
    raw_id_fields = ('company', 'created_by')


# --------------------------------------------------
# Camera Status
# --------------------------------------------------
@admin.register(CameraStatus)
class CameraStatusAdmin(admin.ModelAdmin):
    list_display = (
        'camera', 'company',
        'status_type', 'status_date',
        'connection_stability'
    )
    list_filter = ('status_type', 'status_date', 'company')
    date_hierarchy = 'status_date'
    raw_id_fields = ('company', 'camera')


# --------------------------------------------------
# Camera Issues
# --------------------------------------------------
@admin.register(CameraIssue)
class CameraIssueAdmin(admin.ModelAdmin):
    list_display = (
        'camera', 'company',
        'issue_type', 'status',
        'detected_at', 'resolved_at',
        'technician_notified'
    )
    list_filter = ('issue_type', 'status', 'technician_notified')
    date_hierarchy = 'detected_at'
    raw_id_fields = ('company', 'camera')


# --------------------------------------------------
# Camera Connection Summary
# --------------------------------------------------
@admin.register(CameraConnectionSummary)
class CameraConnectionSummaryAdmin(admin.ModelAdmin):
    list_display = (
        'company', 'summary_date',
        'total_cameras', 'connected_cameras',
        'online_count', 'offline_count',
        'connection_stability'
    )
    list_filter = ('summary_date', 'company')
    date_hierarchy = 'summary_date'
    raw_id_fields = ('company',)


# --------------------------------------------------
# Site Camera Distribution
# --------------------------------------------------
@admin.register(SiteCameraDistribution)
class SiteCameraDistributionAdmin(admin.ModelAdmin):
    list_display = (
        'site', 'company',
        'building_name', 'camera_count',
        'distribution_date'
    )
    list_filter = ('distribution_date', 'company')
    date_hierarchy = 'distribution_date'
    raw_id_fields = ('company', 'site')


# --------------------------------------------------
# Abnormal Behavior
# --------------------------------------------------
@admin.register(AbnormalBehavior)
class AbnormalBehaviorAdmin(admin.ModelAdmin):
    list_display = (
        'behavior_type', 'severity',
        'status', 'camera',
        'employee', 'detected_at'
    )
    list_filter = ('behavior_type', 'severity', 'status', 'company')
    search_fields = ('description',)
    date_hierarchy = 'detected_at'
    raw_id_fields = ('company', 'camera', 'employee', 'reviewed_by')


# --------------------------------------------------
# Abnormal Behavior Summary
# --------------------------------------------------
@admin.register(AbnormalBehaviorSummary)
class AbnormalBehaviorSummaryAdmin(admin.ModelAdmin):
    list_display = (
        'company', 'summary_date',
        'time_slot', 'total_count',
        'unauthorized_entry_count', 'smoking_count', 'no_mask_count'
    )
    list_filter = ('summary_date', 'company')
    date_hierarchy = 'summary_date'
    raw_id_fields = ('company',)


# --------------------------------------------------
# Employee Abnormality
# --------------------------------------------------
@admin.register(EmployeeAbnormality)
class EmployeeAbnormalityAdmin(admin.ModelAdmin):
    list_display = (
        'employee', 'abnormality_type',
        'severity', 'status',
        'detected_at'
    )
    list_filter = ('abnormality_type', 'severity', 'status', 'company')
    search_fields = ('employee__full_name', 'description')
    date_hierarchy = 'detected_at'
    raw_id_fields = ('company', 'employee', 'camera', 'reviewed_by')


# --------------------------------------------------
# Abnormality Summary
# --------------------------------------------------
@admin.register(AbnormalitySummary)
class AbnormalitySummaryAdmin(admin.ModelAdmin):
    list_display = (
        'company', 'summary_date',
        'total_abnormalities',
        'high_severity_count',
        'unresolved_count'
    )
    list_filter = ('summary_date', 'company')
    date_hierarchy = 'summary_date'
    raw_id_fields = ('company',)


# --------------------------------------------------
# Video Settings
# --------------------------------------------------
@admin.register(VideoSettings)
class VideoSettingsAdmin(admin.ModelAdmin):
    list_display = (
        'user', 'company',
        'playback_quality',
        'playback_speed',
        'autoplay', 'muted'
    )
    list_filter = ('playback_quality', 'playback_speed', 'autoplay')
    raw_id_fields = ('company', 'user')


# --------------------------------------------------
# Photo Approval
# --------------------------------------------------
@admin.register(PhotoApproval)
class PhotoApprovalAdmin(admin.ModelAdmin):
    list_display = (
        'employee', 'camera',
        'status', 'captured_at',
        'approved_by'
    )
    list_filter = ('status', 'company')
    search_fields = ('employee__full_name', 'source')
    date_hierarchy = 'captured_at'
    raw_id_fields = (
        'company', 'employee',
        'camera', 'approved_by', 'rejected_by'
    )


# --------------------------------------------------
# Photo Approval Summary
# --------------------------------------------------
@admin.register(PhotoApprovalSummary)
class PhotoApprovalSummaryAdmin(admin.ModelAdmin):
    list_display = (
        'company', 'summary_date',
        'pending_count',
        'approved_count',
        'rejected_count',
        'total_count'
    )
    list_filter = ('summary_date', 'company')
    date_hierarchy = 'summary_date'
    raw_id_fields = ('company',)
