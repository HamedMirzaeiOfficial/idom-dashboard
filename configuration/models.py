from django.db import models
from organization.models import Company


class VisionCapabilityCategory(models.Model):
    """Vision Capability Category (Worker Safety, Emergency Events, etc.)"""
    name = models.CharField(max_length=100)
    slug = models.SlugField(max_length=100, unique=True)
    description = models.TextField(null=True, blank=True)
    icon = models.CharField(max_length=50, null=True, blank=True)
    order = models.IntegerField(default=0)
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['order', 'name']

    def __str__(self):
        return self.name


class VisionCapability(models.Model):
    """ Vision Capabilities Model (PPE Compliance, Slip And Fall, etc.)"""
    company = models.ForeignKey(Company, on_delete=models.CASCADE, related_name='vision_capabilities')
    category = models.ForeignKey(VisionCapabilityCategory, on_delete=models.SET_NULL, null=True, blank=True, related_name='capabilities')
    name = models.CharField(max_length=200, help_text='example: PPE Compliance, Slip And Fall')
    slug = models.SlugField(max_length=200)
    description = models.TextField()
    short_description = models.CharField(max_length=500, null=True, blank=True)
    image = models.ImageField(upload_to='capabilities/', null=True, blank=True, help_text='example: image of the capability card')
    video_url = models.URLField(null=True, blank=True)
    is_enabled = models.BooleanField(default=False)
    is_recommended = models.BooleanField(default=False)
    order = models.IntegerField(default=0)
    tags = models.JSONField(default=list, null=True, blank=True)
    metadata = models.JSONField(default=dict, null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        unique_together = ['company', 'slug']
        ordering = ['order', 'name']
        indexes = [
            models.Index(fields=['company', 'is_enabled']),
            models.Index(fields=['category', 'is_enabled']),
            models.Index(fields=['is_recommended']),
        ]

    def __str__(self):
        return f"{self.name} - {self.company.name}"


class CameraConfiguration(models.Model):
    """Camera Configuration Model in Configuration"""
    class ResolutionChoice(models.TextChoices):
        FULL_HD = 'full_hd', 'Full HD (1920x1080)'
        HD = 'hd', 'HD (1280x720)'
        SD = 'sd', 'SD (640x480)'

    class FrameRateChoice(models.TextChoices):
        FPS_60 = '60', '60 FPS'
        FPS_30 = '30', '30 FPS'
        FPS_15 = '15', '15 FPS'

    class AlertMethodChoice(models.TextChoices):
        EMAIL = 'email', 'Email'
        SMS = 'sms', 'SMS'
        PUSH_ALERT = 'push_alert', 'Push Alert'

    class AlertDelayChoice(models.TextChoices):
        SEC_10 = '10_sec', '10 Sec'
        SEC_30 = '30_sec', '30 Sec'
        MIN_1 = '1_min', '1 Min'
        CUSTOM = 'custom', 'Custom Duration'

    company = models.OneToOneField(Company, on_delete=models.CASCADE, related_name='camera_config')
    liveness_threshold = models.IntegerField(default=50, help_text='Drag the slider or type a precise percentage (0-100%)')
    resolution = models.CharField(max_length=20, choices=ResolutionChoice.choices, default=ResolutionChoice.FULL_HD, help_text='Select the video capture quality')
    frame_rate = models.CharField(max_length=10, choices=FrameRateChoice.choices, default=FrameRateChoice.FPS_60, help_text='Adjust capture smoothness')
    alert_method = models.CharField(max_length=20, choices=AlertMethodChoice.choices, default=AlertMethodChoice.EMAIL, help_text='Choose how alerts are presented')
    alert_trigger_delay = models.CharField(max_length=20, choices=AlertDelayChoice.choices, default=AlertDelayChoice.SEC_10, help_text='Time before sending an alert')
    custom_delay_seconds = models.IntegerField(null=True, blank=True, help_text='example: 25 Sec')
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)


    def __str__(self):
        return f"Camera Config - {self.company.name}"


class ReportingPreferences(models.Model):
    """Reporting Preferences Model in Configuration"""
    class ReportViewModeChoice(models.TextChoices):
        SUMMARY = 'summary', 'Summary View'
        DETAILED = 'detailed', 'Detailed View'
        GRAPH_FOCUSED = 'graph_focused', 'Graph-Focused View'

    class DataRefreshIntervalChoice(models.TextChoices):
        REAL_TIME = 'real_time', 'Real-Time'
        EVERY_1_MIN = '1_min', 'Every 1 Min'
        EVERY_5_MIN = '5_min', 'Every 5 Min'

    class ExportFormatChoice(models.TextChoices):
        PDF = 'pdf', 'PDF'
        EXCEL = 'excel', 'Excel'
        CSV = 'csv', 'CSV'

    company = models.OneToOneField(Company, on_delete=models.CASCADE, related_name='reporting_preferences')
    report_view_mode = models.CharField(max_length=20, choices=ReportViewModeChoice.choices, default=ReportViewModeChoice.SUMMARY, help_text='Selects how data visuals are displayed')
    data_refresh_interval = models.CharField(max_length=20, choices=DataRefreshIntervalChoice.choices, default=DataRefreshIntervalChoice.REAL_TIME, help_text='Sets the frequency of data updates')
    export_format = models.CharField(max_length=20, choices=ExportFormatChoice.choices, default=ExportFormatChoice.PDF, help_text='Chooses the file type for data export')
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)


    def __str__(self):
        return f"Reporting Preferences - {self.company.name}"

