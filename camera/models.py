"""
Models related to cameras and monitoring
"""
from django.db import models
from organization.models import Company


class Camera(models.Model):
    """Camera - Connected to NVR with Channel and Brand"""
    class Status(models.TextChoices):
        ACTIVE = 'active', 'Active'
        INACTIVE = 'inactive', 'Inactive'
        ONLINE = 'online', 'Online'
        OFFLINE = 'offline', 'Offline'
        MAINTENANCE = 'maintenance', 'Maintenance'

    class CameraType(models.TextChoices):
        INDOOR = 'indoor', 'Indoor'
        OUTDOOR = 'outdoor', 'Outdoor'
        PTZ = 'ptz', 'PTZ'
        DOME = 'dome', 'Dome'
        BULLET = 'bullet', 'Bullet'

    company = models.ForeignKey(Company, on_delete=models.CASCADE, related_name='cameras')
    nvr = models.ForeignKey('NVR', on_delete=models.SET_NULL, null=True, blank=True, related_name='cameras')
    name = models.CharField(max_length=200)
    camera_id = models.CharField(max_length=100, unique=True)
    camera_type = models.CharField(max_length=20, choices=CameraType.choices, default=CameraType.INDOOR)
    brand = models.CharField(max_length=100, null=True, blank=True, help_text='example: Hikvision')
    channel_number = models.IntegerField(null=True, blank=True, help_text='example: 1')
    ip_address = models.GenericIPAddressField(null=True, blank=True)
    port = models.IntegerField(default=80, null=True, blank=True)
    rtsp_url = models.URLField(null=True, blank=True)
    location = models.CharField(max_length=200, null=True, blank=True)
    latitude = models.DecimalField(max_digits=9, decimal_places=6, null=True, blank=True)
    longitude = models.DecimalField(max_digits=9, decimal_places=6, null=True, blank=True)
    status = models.CharField(max_length=20, choices=Status.choices, default=Status.ACTIVE)
    is_recording = models.BooleanField(default=False)
    is_enabled = models.BooleanField(default=True)
    last_seen = models.DateTimeField(null=True, blank=True)
    notes = models.TextField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['name']
        indexes = [
            models.Index(fields=['company', 'status']),
            models.Index(fields=['camera_id']),
            models.Index(fields=['nvr', 'channel_number']),
            models.Index(fields=['nvr', 'status']),
        ]

    def __str__(self):
        return f"{self.name} ({self.camera_id})"


class AbnormalBehavior(models.Model):
    """Abnormal Behavior - Identified Behaviors"""
    class BehaviorType(models.TextChoices):
        UNAUTHORIZED_ENTRY = 'unauthorized_entry', 'Unauthorized Entry'
        SMOKING = 'smoking', 'Smoking'
        NO_MASK = 'no_mask', 'No Mask'
        LOITERING = 'loitering', 'Loitering'
        FIGHTING = 'fighting', 'Fighting'
        TRESPASSING = 'trespassing', 'Trespassing'
        SUSPICIOUS_ACTIVITY = 'suspicious_activity', 'Suspicious Activity'
        VIOLENCE = 'violence', 'Violence'
        THEFT = 'theft', 'Theft'
        VANDALISM = 'vandalism', 'Vandalism'

    class Severity(models.TextChoices):
        LOW = 'low', 'Low'
        MEDIUM = 'medium', 'Medium'
        HIGH = 'high', 'High'
        CRITICAL = 'critical', 'Critical'

    class Status(models.TextChoices):
        DETECTED = 'detected', 'Detected'
        REVIEWED = 'reviewed', 'Reviewed'
        CONFIRMED = 'confirmed', 'Confirmed'
        FALSE_ALARM = 'false_alarm', 'False Alarm'
        RESOLVED = 'resolved', 'Resolved'

    company = models.ForeignKey(Company, on_delete=models.CASCADE, related_name='abnormal_behaviors')
    camera = models.ForeignKey(Camera, on_delete=models.CASCADE, related_name='abnormal_behaviors')
    behavior_type = models.CharField(max_length=30, choices=BehaviorType.choices)
    detected_at = models.DateTimeField()
    time_slot = models.CharField(max_length=50, null=True, blank=True)
    severity = models.CharField(max_length=20, choices=Severity.choices, default=Severity.MEDIUM)
    status = models.CharField(max_length=20, choices=Status.choices, default=Status.DETECTED)
    description = models.TextField(null=True, blank=True)
    image_url = models.URLField(null=True, blank=True)
    video_url = models.URLField(null=True, blank=True)
    employee = models.ForeignKey('organization.Employee', on_delete=models.SET_NULL, null=True, blank=True, related_name='abnormal_behaviors')
    reviewed_by = models.ForeignKey('organization.CompanyUser', on_delete=models.SET_NULL, null=True, blank=True, related_name='reviewed_behaviors')
    review_notes = models.TextField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-detected_at']
        indexes = [
            models.Index(fields=['company', 'detected_at']),
            models.Index(fields=['camera', 'detected_at']),
            models.Index(fields=['behavior_type', 'detected_at']),
            models.Index(fields=['status']),
        ]

    def __str__(self):
        return f"{self.get_behavior_type_display()} - {self.detected_at}"


class AbnormalBehaviorSummary(models.Model):
    """Abnormal Behavior Summary - For Dashboard"""
    company = models.ForeignKey(Company, on_delete=models.CASCADE, related_name='abnormal_behavior_summaries')
    summary_date = models.DateField()
    time_slot = models.CharField(max_length=50)  # example: "08:00-10:00"
    unauthorized_entry_count = models.IntegerField(default=0)
    smoking_count = models.IntegerField(default=0)
    no_mask_count = models.IntegerField(default=0)
    total_count = models.IntegerField(default=0)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        unique_together = ['company', 'summary_date', 'time_slot']
        ordering = ['-summary_date', 'time_slot']
        indexes = [
            models.Index(fields=['company', 'summary_date']),
        ]

    def __str__(self):
        return f"{self.company.name} - {self.summary_date} - {self.time_slot}"


class EmployeeAbnormality(models.Model):
    """Employee Abnormality - For Abnormalities Modal"""
    class AbnormalityType(models.TextChoices):
        UNAUTHORIZED_ENTRY = 'unauthorized_entry', 'Unauthorized Entry'
        MISSING_CLOCK_IN = 'missing_clock_in', 'Missing Clock In'
        EARLY_EXIT = 'early_exit', 'Early Exit'
        EXTENDED_IDLE_TIME = 'extended_idle_time', 'Extended Idle Time'
        LONG_BREAKS = 'long_breaks', 'Long Breaks'
        SMOKING = 'smoking', 'Smoking'
        NO_MASK = 'no_mask', 'No Mask'
        UNAUTHORIZED_ACCESS = 'unauthorized_access', 'Unauthorized Access'
        MULTIPLE_VIOLATIONS = 'multiple_violations', 'Multiple Violations'

    class Severity(models.TextChoices):
        LOW = 'low', 'Low'
        MEDIUM = 'medium', 'Medium'
        HIGH = 'high', 'High'
        CRITICAL = 'critical', 'Critical'

    class Status(models.TextChoices):
        UNRESOLVED = 'unresolved', 'Unresolved'
        RESOLVED = 'resolved', 'Resolved'
        IN_REVIEW = 'in_review', 'In Review'
        DISMISSED = 'dismissed', 'Dismissed'

    company = models.ForeignKey(Company, on_delete=models.CASCADE, related_name='employee_abnormalities')
    employee = models.ForeignKey('organization.Employee', on_delete=models.CASCADE, related_name='abnormalities')
    abnormality_type = models.CharField(max_length=30, choices=AbnormalityType.choices)
    severity = models.CharField(max_length=20, choices=Severity.choices, default=Severity.MEDIUM)
    status = models.CharField(max_length=20, choices=Status.choices, default=Status.UNRESOLVED)
    detected_at = models.DateTimeField()
    start_time = models.DateTimeField(null=True, blank=True)
    end_time = models.DateTimeField(null=True, blank=True)
    description = models.TextField(null=True, blank=True)
    image_url = models.URLField(null=True, blank=True)
    video_url = models.URLField(null=True, blank=True)
    camera = models.ForeignKey(Camera, on_delete=models.SET_NULL, null=True, blank=True, related_name='employee_abnormalities')
    reviewed_by = models.ForeignKey('organization.CompanyUser', on_delete=models.SET_NULL, null=True, blank=True, related_name='reviewed_abnormalities')
    review_notes = models.TextField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-detected_at']
        indexes = [
            models.Index(fields=['company', 'severity', 'status']),
            models.Index(fields=['employee', '-detected_at']),
            models.Index(fields=['abnormality_type', '-detected_at']),
            models.Index(fields=['status', '-detected_at']),
        ]

    def __str__(self):
        return f"{self.employee.full_name} - {self.get_abnormality_type_display()} - {self.detected_at}"


class AbnormalitySummary(models.Model):
    """Abnormality Summary - For Abnormalities Modal"""
    company = models.ForeignKey(Company, on_delete=models.CASCADE, related_name='abnormality_summaries')
    summary_date = models.DateField(unique=True)
    total_abnormalities = models.IntegerField(default=0)
    employees_involved = models.IntegerField(default=0)
    unauthorized_entry_count = models.IntegerField(default=0)
    missing_clock_in_count = models.IntegerField(default=0)
    early_exit_count = models.IntegerField(default=0)
    extended_idle_time_count = models.IntegerField(default=0)
    long_breaks_count = models.IntegerField(default=0)
    smoking_count = models.IntegerField(default=0)
    high_severity_count = models.IntegerField(default=0)
    medium_severity_count = models.IntegerField(default=0)
    low_severity_count = models.IntegerField(default=0)
    unresolved_count = models.IntegerField(default=0)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-summary_date']
        indexes = [
            models.Index(fields=['company', 'summary_date']),
        ]

    def __str__(self):
        return f"{self.company.name} - {self.summary_date} - {self.total_abnormalities} abnormalities"


class NVR(models.Model):
    """NVR (Network Video Recorder) - For NVR Management (Username & Password or RTSP Link)"""
    class Status(models.TextChoices):
        ENABLED = 'enabled', 'Enabled'
        DISABLED = 'disabled', 'Disabled'
        MAINTENANCE = 'maintenance', 'Maintenance'
        OFFLINE = 'offline', 'Offline'

    class ConnectionMethod(models.TextChoices):
        USERNAME_PASSWORD = 'username_password', 'Username & Password'
        RTSP_LINK = 'rtsp_link', 'RTSP Link'

    company = models.ForeignKey(Company, on_delete=models.CASCADE, related_name='nvrs')
    name = models.CharField(max_length=200, help_text='example: Main Building NVR')
    model = models.CharField(max_length=200, help_text='example: DS-7616NI-K2')
    connection_method = models.CharField(max_length=20, choices=ConnectionMethod.choices, default=ConnectionMethod.USERNAME_PASSWORD)
    ip_address = models.GenericIPAddressField(null=True, blank=True, help_text='example: 192.168.1.100')
    port = models.IntegerField(default=8000, null=True, blank=True, help_text='example: 554')
    username = models.CharField(max_length=100, null=True, blank=True, help_text='Admin username')
    password = models.CharField(max_length=100, null=True, blank=True, help_text='Admin password')
    rtsp_url = models.URLField(null=True, blank=True, help_text='example: rtsp://...')
    status = models.CharField(max_length=20, choices=Status.choices, default=Status.ENABLED)
    location = models.CharField(max_length=200, null=True, blank=True)
    total_channels = models.IntegerField(default=16, help_text='example: 16')
    connected_cameras_count = models.IntegerField(default=0)
    firmware_version = models.CharField(max_length=50, null=True, blank=True)
    serial_number = models.CharField(max_length=100, null=True, blank=True)
    last_seen = models.DateTimeField(null=True, blank=True)
    notes = models.TextField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['name']
        indexes = [
            models.Index(fields=['company', 'status']),
            models.Index(fields=['model']),
        ]

    def __str__(self):
        return f"{self.name} ({self.model})"

    @property
    def is_active(self):
        """Check if NVR is active"""
        return self.status == self.Status.ENABLED



# ----------------------------------------------------------------------------------------------------------------------
class CameraSettings(models.Model):
    """Camera Settings - For Camera Settings Modal (Camera Name, Channel Number, Camera Type, Status, Resolution, Frame Rate, RTSP URL)"""
    class Resolution(models.TextChoices):
        HD_720P = '720p', '720p (1280*720)'
        FULL_HD_1080P = '1080p', '1080p (1920*1080)'
        UHD_4K = '4k', '4K (3840*2160)'
        SD_480P = '480p', '480p (640*480)'
        CUSTOM = 'custom', 'Custom'

    class FrameRate(models.TextChoices):
        FPS_15 = '15', '15 FPS'
        FPS_30 = '30', '30 FPS'
        FPS_60 = '60', '60 FPS'
        FPS_120 = '120', '120 FPS'
        CUSTOM = 'custom', 'Custom'

    class Quality(models.TextChoices):
        LOW = 'low', 'Low'
        MEDIUM = 'medium', 'Medium'
        HIGH = 'high', 'High'
        ULTRA = 'ultra', 'Ultra'

    company = models.ForeignKey(Company, on_delete=models.CASCADE, related_name='camera_settings')
    camera = models.OneToOneField(Camera, on_delete=models.CASCADE, related_name='settings')
    resolution = models.CharField(max_length=20, choices=Resolution.choices, default=Resolution.FULL_HD_1080P)
    custom_resolution_width = models.IntegerField(null=True, blank=True)
    custom_resolution_height = models.IntegerField(null=True, blank=True)
    frame_rate = models.CharField(max_length=20, choices=FrameRate.choices, default=FrameRate.FPS_30)
    custom_frame_rate = models.IntegerField(null=True, blank=True)
    quality = models.CharField(max_length=20, choices=Quality.choices, default=Quality.HIGH)
    bitrate = models.IntegerField(null=True, blank=True)
    brightness = models.IntegerField(default=50)
    contrast = models.IntegerField(default=50)
    saturation = models.IntegerField(default=50)
    auto_focus = models.BooleanField(default=True)
    night_vision = models.BooleanField(default=False)
    motion_detection = models.BooleanField(default=True)
    audio_enabled = models.BooleanField(default=False)
    recording_enabled = models.BooleanField(default=True)
    is_default = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        indexes = [
            models.Index(fields=['company', 'camera']),
            models.Index(fields=['is_default']),
        ]

    def __str__(self):
        return f"{self.camera.name} - {self.get_resolution_display()} @ {self.get_frame_rate_display()}"

    @property
    def effective_resolution(self):
        """Effective Resolution"""
        if self.resolution == self.Resolution.CUSTOM and self.custom_resolution_width and self.custom_resolution_height:
            return f"{self.custom_resolution_width}x{self.custom_resolution_height}"
        return self.get_resolution_display()

    @property
    def effective_frame_rate(self):
        """Effective Frame Rate"""
        if self.frame_rate == self.FrameRate.CUSTOM and self.custom_frame_rate:
            return f"{self.custom_frame_rate} FPS"
        return self.get_frame_rate_display()


class VideoSettings(models.Model):
    """Video Settings - For Video Player"""
    class PlaybackQuality(models.TextChoices):
        AUTO = 'auto', 'Auto'
        LOW = 'low', 'Low'
        MEDIUM = 'medium', 'Medium'
        HIGH = 'high', 'High'
        ORIGINAL = 'original', 'Original'

    class PlaybackSpeed(models.TextChoices):
        SPEED_0_25 = '0.25', '0.25x'
        SPEED_0_5 = '0.5', '0.5x'
        SPEED_0_75 = '0.75', '0.75x'
        SPEED_1 = '1', '1x (Normal)'
        SPEED_1_25 = '1.25', '1.25x'
        SPEED_1_5 = '1.5', '1.5x'
        SPEED_2 = '2', '2x'
        SPEED_4 = '4', '4x'

    company = models.ForeignKey(Company, on_delete=models.CASCADE, related_name='video_settings')
    user = models.ForeignKey('organization.CompanyUser', on_delete=models.CASCADE, related_name='video_settings')
    playback_quality = models.CharField(max_length=20, choices=PlaybackQuality.choices, default=PlaybackQuality.AUTO)
    playback_speed = models.CharField(max_length=10, choices=PlaybackSpeed.choices, default=PlaybackSpeed.SPEED_1)
    autoplay = models.BooleanField(default=False)
    loop = models.BooleanField(default=False)
    muted = models.BooleanField(default=False)
    show_controls = models.BooleanField(default=True)
    show_timeline = models.BooleanField(default=True)
    enable_fullscreen = models.BooleanField(default=True)
    enable_picture_in_picture = models.BooleanField(default=False)
    default_volume = models.IntegerField(default=50)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        unique_together = ['company', 'user']
        indexes = [
            models.Index(fields=['company', 'user']),
        ]

    def __str__(self):
        return f"{self.user.user.username if self.user else 'N/A'} - {self.get_playback_quality_display()} @ {self.get_playback_speed_display()}"


class CameraPreset(models.Model):
    """Camera Preset - For Preset Settings (Camera Name, Channel Number, Camera Type, Status, Resolution, Frame Rate, RTSP URL)"""
    company = models.ForeignKey(Company, on_delete=models.CASCADE, related_name='camera_presets')
    name = models.CharField(max_length=100)
    description = models.TextField(null=True, blank=True)
    resolution = models.CharField(max_length=20, choices=CameraSettings.Resolution.choices)
    frame_rate = models.CharField(max_length=20, choices=CameraSettings.FrameRate.choices)
    quality = models.CharField(max_length=20, choices=CameraSettings.Quality.choices)
    brightness = models.IntegerField(default=50)
    contrast = models.IntegerField(default=50)
    saturation = models.IntegerField(default=50)
    is_default = models.BooleanField(default=False)
    is_shared = models.BooleanField(default=False)
    created_by = models.ForeignKey('organization.CompanyUser', on_delete=models.SET_NULL, null=True, related_name='created_camera_presets')
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        unique_together = ['company', 'name']
        indexes = [
            models.Index(fields=['company', 'is_default']),
            models.Index(fields=['is_shared']),
        ]

    def __str__(self):
        return f"{self.name} - {self.company.name}"


# ----------------------------------------------------------------------------------------------------------------------
class CameraStatus(models.Model):
    """Camera Status - For Connected Cameras Modal"""
    class StatusType(models.TextChoices):
        ONLINE = 'online', 'Online'
        OFFLINE = 'offline', 'Offline'
        LOW_QUALITY_STREAM = 'low_quality_stream', 'Low Quality Stream'
        MAINTENANCE = 'maintenance', 'Maintenance'
        CONNECTING = 'connecting', 'Connecting'

    company = models.ForeignKey(Company, on_delete=models.CASCADE, related_name='camera_statuses')
    camera = models.ForeignKey(Camera, on_delete=models.CASCADE, related_name='statuses')
    status_type = models.CharField(max_length=30, choices=StatusType.choices)
    status_date = models.DateField()
    connection_stability = models.DecimalField(max_digits=5, decimal_places=2, default=0)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        unique_together = ['company', 'camera', 'status_date']
        ordering = ['-status_date', 'camera']
        indexes = [
            models.Index(fields=['company', 'status_date']),
            models.Index(fields=['status_type', 'status_date']),
        ]

    def __str__(self):
        return f"{self.camera.name} - {self.get_status_type_display()} - {self.status_date.strftime('%Y-%m-%d')}"


class CameraIssue(models.Model):
    """Camera Issues - For Recent Issues"""
    class IssueType(models.TextChoices):
        STREAM_LOST = 'stream_lost', 'Stream Lost'
        LOW_RESOLUTION = 'low_resolution', 'Low Resolution'
        CONNECTION_FAILED = 'connection_failed', 'Connection Failed'
        CAMERA_OFFLINE = 'camera_offline', 'Camera Offline'
        POOR_QUALITY = 'poor_quality', 'Poor Quality'
        HARDWARE_ERROR = 'hardware_error', 'Hardware Error'

    class IssueStatus(models.TextChoices):
        DETECTED = 'detected', 'Detected'
        IN_PROGRESS = 'in_progress', 'In Progress'
        RESOLVED = 'resolved', 'Resolved'
        AUTO_RECONNECTED = 'auto_reconnected', 'Auto Reconnected'
        TECHNICIAN_REQUIRED = 'technician_required', 'Technician Required'

    company = models.ForeignKey(Company, on_delete=models.CASCADE, related_name='camera_issues')
    camera = models.ForeignKey(Camera, on_delete=models.CASCADE, related_name='issues')
    issue_type = models.CharField(max_length=30, choices=IssueType.choices)
    status = models.CharField(max_length=30, choices=IssueStatus.choices, default=IssueStatus.DETECTED)
    detected_at = models.DateTimeField()
    resolved_at = models.DateTimeField(null=True, blank=True)
    description = models.TextField(null=True, blank=True)
    auto_reconnect_attempted = models.BooleanField(default=False)
    technician_notified = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-detected_at']
        indexes = [
            models.Index(fields=['company', 'status', '-detected_at']),
            models.Index(fields=['camera', '-detected_at']),
            models.Index(fields=['issue_type', '-detected_at']),
        ]

    def __str__(self):
        return f"{self.camera.name} - {self.get_issue_type_display()} - {self.detected_at.strftime('%Y-%m-%d %H:%M:%S')}"


class SiteCameraDistribution(models.Model):
    """Camera Distribution - For Site & Building Distribution"""
    company = models.ForeignKey(Company, on_delete=models.CASCADE, related_name='site_camera_distributions')
    site = models.ForeignKey('organization.Site', on_delete=models.CASCADE, related_name='camera_distributions')
    building_name = models.CharField(max_length=200, null=True, blank=True)  # like Headquarters, Warehouse, Production Zone
    camera_count = models.IntegerField(default=0)
    distribution_date = models.DateField()
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        unique_together = ['company', 'site', 'building_name', 'distribution_date']
        ordering = ['-distribution_date', 'site']
        indexes = [
            models.Index(fields=['company', 'distribution_date']),
            models.Index(fields=['site', 'distribution_date']),
        ]

    def __str__(self):
        return f"{self.site.name} - {self.building_name or 'N/A'} - {self.camera_count} cameras - {self.distribution_date.strftime('%Y-%m-%d')}"


class CameraConnectionSummary(models.Model):
    """Camera Connection Summary - For Connected Cameras Modal"""
    company = models.ForeignKey(Company, on_delete=models.CASCADE, related_name='camera_connection_summaries')
    summary_date = models.DateField(unique=True)
    total_cameras = models.IntegerField(default=0)
    connected_cameras = models.IntegerField(default=0)
    online_count = models.IntegerField(default=0)
    offline_count = models.IntegerField(default=0)
    low_quality_stream_count = models.IntegerField(default=0)
    connection_stability = models.DecimalField(max_digits=5, decimal_places=2, default=0)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-summary_date']
        indexes = [
            models.Index(fields=['company', 'summary_date']),
        ]

    def __str__(self):
        return f"{self.company.name} - {self.summary_date.strftime('%Y-%m-%d')} - {self.connected_cameras}/{self.total_cameras}"


# ----------------------------------------------------------------------------------------------------------------------
"""
Models related to images and their approval
"""
    
class PhotoApproval(models.Model):
    """Images Pending To Approval - For Photos Pending To Approval"""
    class ApprovalStatus(models.TextChoices):
        PENDING = 'pending', 'Pending'
        APPROVED = 'approved', 'Approved'
        REJECTED = 'rejected', 'Rejected'
        RECHECK = 'recheck', 'Recheck'

    company = models.ForeignKey('organization.Company', on_delete=models.CASCADE, related_name='photo_approvals')
    employee = models.ForeignKey('organization.Employee', on_delete=models.CASCADE, related_name='photo_approvals')
    camera = models.ForeignKey(Camera, on_delete=models.CASCADE, related_name='photo_approvals')
    source = models.CharField(max_length=200)  # like "Gate A Camera"
    photo_url = models.URLField()
    thumbnail_url = models.URLField(null=True, blank=True)
    status = models.CharField(max_length=20, choices=ApprovalStatus.choices, default=ApprovalStatus.PENDING)
    captured_at = models.DateTimeField()
    approved_by = models.ForeignKey('organization.CompanyUser', on_delete=models.SET_NULL, null=True, blank=True, related_name='approved_photos')
    rejected_by = models.ForeignKey('organization.CompanyUser', on_delete=models.SET_NULL, null=True, blank=True, related_name='rejected_photos')
    approval_notes = models.TextField(null=True, blank=True)
    rejection_reason = models.TextField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-captured_at']
        indexes = [
            models.Index(fields=['company', 'status', '-captured_at']),
            models.Index(fields=['employee', '-captured_at']),
            models.Index(fields=['camera', '-captured_at']),
        ]

    def __str__(self):
        return f"{self.employee.full_name} - {self.get_status_display()} - {self.captured_at.strftime('%Y-%m-%d %H:%M:%S')}"


class PhotoApprovalSummary(models.Model):
    """Photo Approval Summary - For Photos Pending To Approval Modal"""
    company = models.ForeignKey(Company, on_delete=models.CASCADE, related_name='photo_approval_summaries')
    summary_date = models.DateField(unique=True)
    pending_count = models.IntegerField(default=0)
    approved_count = models.IntegerField(default=0)
    rejected_count = models.IntegerField(default=0)
    recheck_count = models.IntegerField(default=0)
    total_count = models.IntegerField(default=0)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-summary_date']
        indexes = [
            models.Index(fields=['company', 'summary_date']),
        ]

    def __str__(self):
        return f"{self.company.name} - {self.summary_date.strftime('%Y-%m-%d')} - {self.pending_count} pending"
