from django.db import models
from organization.models import Company, Employee


class Event(models.Model):
    """Event Model - For Events List and Event Details"""
    class EventType(models.TextChoices):
        MEETING = 'meeting', 'Meeting'
        TRAINING = 'training', 'Training'
        HOLIDAY = 'holiday', 'Holiday'
        EMERGENCY = 'emergency', 'Emergency'
        MAINTENANCE = 'maintenance', 'Maintenance'
        CELEBRATION = 'celebration', 'Celebration'
        UNAUTHORIZED_AREA = 'unauthorized_area', 'Unauthorized Area'
        MASK_MISSING = 'mask_missing', 'Mask Missing'
        NO_MASK_DETECTED = 'no_mask_detected', 'No Mask Detected'
        ABNORMAL_BEHAVIOR = 'abnormal_behavior', 'Abnormal Behavior'
        SECURITY_ALERT = 'security_alert', 'Security Alert'
        OTHER = 'other', 'Other'

    class Status(models.TextChoices):
        UPCOMING = 'upcoming', 'Upcoming'
        ONGOING = 'ongoing', 'Ongoing'
        COMPLETED = 'completed', 'Completed'
        CANCELLED = 'cancelled', 'Cancelled'
        RESOLVED = 'resolved', 'Resolved'
        PENDING = 'pending', 'Pending'
        IN_REVIEW = 'in_review', 'In Review'

    class Severity(models.TextChoices):
        INFO = 'info', 'Info'
        WARNING = 'warning', 'Warning'
        CRITICAL = 'critical', 'Critical'
        LOW = 'low', 'Low'
        MEDIUM = 'medium', 'Medium'
        HIGH = 'high', 'High'

    company = models.ForeignKey(Company, on_delete=models.CASCADE, related_name='events')
    title = models.CharField(max_length=200)
    description = models.TextField(null=True, blank=True)
    event_type = models.CharField(max_length=30, choices=EventType.choices, default=EventType.OTHER)
    start_date = models.DateTimeField()
    end_date = models.DateTimeField(null=True, blank=True)
    location = models.CharField(max_length=200, null=True, blank=True)
    status = models.CharField(max_length=20, choices=Status.choices, default=Status.PENDING)
    severity = models.CharField(max_length=20, choices=Severity.choices, default=Severity.INFO)
    camera = models.ForeignKey('camera.Camera', on_delete=models.SET_NULL, null=True, blank=True, related_name='events')
    employee = models.ForeignKey('organization.Employee', on_delete=models.SET_NULL, null=True, blank=True, related_name='events')
    video_url = models.URLField(null=True, blank=True)
    thumbnail_url = models.URLField(null=True, blank=True)
    image_url = models.URLField(null=True, blank=True)
    attendees = models.ManyToManyField('organization.Employee', related_name='attended_events', blank=True)
    created_by = models.ForeignKey('organization.CompanyUser', on_delete=models.SET_NULL, null=True, related_name='created_events')
    resolved_at = models.DateTimeField(null=True, blank=True)
    resolved_by = models.ForeignKey('organization.CompanyUser', on_delete=models.SET_NULL, null=True, blank=True, related_name='resolved_events')
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-start_date']
        indexes = [
            models.Index(fields=['company', 'start_date']),
            models.Index(fields=['event_type', 'status']),
            models.Index(fields=['severity', 'status']),
            models.Index(fields=['camera', '-start_date']),
            models.Index(fields=['employee', '-start_date']),
        ]

    def __str__(self):
        return f"{self.title} - {self.start_date}"


class ExceptionRequest(models.Model):
    """Exception Request and Approval Model"""
    class ExceptionType(models.TextChoices):
        LATE_ARRIVAL = 'late_arrival', 'Late Arrival'
        EARLY_LEAVE = 'early_leave', 'Early Leave'
        ABSENCE = 'absence', 'Absence'
        OVERTIME = 'overtime', 'Overtime'
        LEAVE = 'leave', 'Leave'
        VACATION = 'vacation', 'Vacation'
        OTHER = 'other', 'Other'

    class Status(models.TextChoices):
        PENDING = 'pending', 'Pending'
        APPROVED = 'approved', 'Approved'
        REJECTED = 'rejected', 'Rejected'
        CANCELLED = 'cancelled', 'Cancelled'

    company = models.ForeignKey(Company, on_delete=models.CASCADE, related_name='exception_requests')
    employee = models.ForeignKey(Employee, on_delete=models.CASCADE, related_name='exception_requests')
    exception_type = models.CharField(max_length=20, choices=ExceptionType.choices)
    request_date = models.DateField()
    start_time = models.DateTimeField(null=True, blank=True)
    end_time = models.DateTimeField(null=True, blank=True)
    reason = models.TextField()
    status = models.CharField(max_length=20, choices=Status.choices, default=Status.PENDING)
    requested_by = models.ForeignKey('organization.CompanyUser', on_delete=models.SET_NULL, null=True, related_name='requested_exceptions')
    approved_by = models.ForeignKey('organization.CompanyUser', on_delete=models.SET_NULL, null=True, blank=True, related_name='approved_exceptions')
    approval_notes = models.TextField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=['company', 'status']),
            models.Index(fields=['employee', 'request_date']),
            models.Index(fields=['status']),
        ]

    def __str__(self):
        return f"{self.employee.full_name} - {self.exception_type} - {self.request_date}"


class EventAssignment(models.Model):
    """Event Assignment Model - For Assigning Events to Departments"""
    class AssignmentType(models.TextChoices):
        SECURITY = 'security', 'Security'
        HR = 'hr', 'Human Resources'
        MANAGER = 'manager', 'Manager'
        SUPERVISOR = 'supervisor', 'Supervisor'
        IT = 'it', 'Information Technology'
        MAINTENANCE = 'maintenance', 'Maintenance'

    company = models.ForeignKey(Company, on_delete=models.CASCADE, related_name='event_assignments')
    event = models.ForeignKey(Event, on_delete=models.CASCADE, related_name='assignments')
    assignment_type = models.CharField(max_length=30, choices=AssignmentType.choices)
    assigned_to = models.ForeignKey('organization.CompanyUser', on_delete=models.SET_NULL, null=True, blank=True, related_name='assigned_events')
    assigned_by = models.ForeignKey('organization.CompanyUser', on_delete=models.SET_NULL, null=True, related_name='assigned_events_by')
    assigned_at = models.DateTimeField(auto_now_add=True)
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-assigned_at']
        indexes = [
            models.Index(fields=['company', 'event', 'is_active']),
            models.Index(fields=['assignment_type', '-assigned_at']),
        ]

    def __str__(self):
        return f"{self.event.title} - {self.assignment_type} - {self.assigned_at}"


class EventNote(models.Model):
    """Event Note Model - For Adding Notes in Event Details"""
    company = models.ForeignKey(Company, on_delete=models.CASCADE, related_name='event_notes')
    event = models.ForeignKey(Event, on_delete=models.CASCADE, related_name='notes')
    note_text = models.TextField()
    created_by = models.ForeignKey('organization.CompanyUser', on_delete=models.SET_NULL, null=True, related_name='event_notes')
    is_internal = models.BooleanField(default=False)  # For Internal Notes
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=['company', 'event', '-created_at']),
            models.Index(fields=['created_by', '-created_at']),
        ]

    def __str__(self):
        return f"{self.event.title} - {self.note_text[:50]}"


class EventFilter(models.Model):
    """Event Filters Model - For Events List"""
    company = models.ForeignKey(Company, on_delete=models.CASCADE, related_name='event_filters')
    filter_name = models.CharField(max_length=100)
    event_type = models.CharField(max_length=30, null=True, blank=True)
    status = models.CharField(max_length=20, null=True, blank=True)
    severity = models.CharField(max_length=20, null=True, blank=True)
    location = models.CharField(max_length=200, null=True, blank=True)
    camera = models.ForeignKey('camera.Camera', on_delete=models.SET_NULL, null=True, blank=True, related_name='event_filters')
    date_from = models.DateField(null=True, blank=True)
    date_to = models.DateField(null=True, blank=True)
    sort_by = models.CharField(max_length=50, default='newest')
    is_saved = models.BooleanField(default=False)
    created_by = models.ForeignKey('organization.CompanyUser', on_delete=models.SET_NULL, null=True, related_name='saved_event_filters')
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=['company', 'is_saved']),
        ]

    def __str__(self):
        return f"{self.filter_name}"

