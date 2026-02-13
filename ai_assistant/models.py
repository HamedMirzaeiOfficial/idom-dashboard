from django.db import models


class ChatCategory(models.Model):
    """Chat Category - for Chat History"""
    company = models.ForeignKey('organization.Company', on_delete=models.CASCADE, related_name='chat_categories')
    name = models.CharField(max_length=200)
    slug = models.SlugField(max_length=200, unique=True)
    description = models.TextField(null=True, blank=True)
    icon = models.CharField(max_length=50, null=True, blank=True)
    order = models.IntegerField(default=0)
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['order', 'name']
        indexes = [
            models.Index(fields=['company', 'is_active']),
            models.Index(fields=['slug']),
        ]

    def __str__(self):
        return f"{self.name} - {self.company.name}"


class ChatMessage(models.Model):
    """Chat Message - for AI Camera Assistant"""
    class MessageType(models.TextChoices):
        USER = 'user', 'User'
        ASSISTANT = 'assistant', 'Assistant'
        SYSTEM = 'system', 'System'

    class MessageStatus(models.TextChoices):
        SENT = 'sent', 'Sent'
        RECEIVED = 'received', 'Received'
        PENDING = 'pending', 'Pending'
        PROCESSING = 'processing', 'Processing'
        ERROR = 'error', 'Error'

    class InputMethod(models.TextChoices):
        TEXT = 'text', 'Text'
        VOICE = 'voice', 'Voice'
        FILE = 'file', 'File'

    company = models.ForeignKey('organization.Company', on_delete=models.CASCADE, related_name='chat_messages')
    user = models.ForeignKey('organization.CompanyUser', on_delete=models.CASCADE, related_name='chat_messages')
    category = models.ForeignKey(ChatCategory, on_delete=models.SET_NULL, null=True, blank=True, related_name='messages')
    message_type = models.CharField(max_length=20, choices=MessageType.choices, default=MessageType.USER)
    status = models.CharField(max_length=20, choices=MessageStatus.choices, default=MessageStatus.SENT)
    input_method = models.CharField(max_length=20, choices=InputMethod.choices, default=InputMethod.TEXT)
    query_text = models.TextField()
    response_text = models.TextField(null=True, blank=True)
    is_voice_message = models.BooleanField(default=False)
    voice_file = models.FileField(upload_to='chat/voice/', null=True, blank=True)
    waveform_data = models.JSONField(null=True, blank=True)
    attachments = models.JSONField(null=True, blank=True)
    metadata = models.JSONField(null=True, blank=True)
    processing_time = models.DecimalField(max_digits=10, decimal_places=2, null=True, blank=True)
    tokens_used = models.IntegerField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=['company', 'user', 'created_at']),
            models.Index(fields=['category', 'message_type']),
            models.Index(fields=['status', 'created_at']),
        ]

    def __str__(self):
        return f"{self.get_message_type_display()} - {self.user.user.username if self.user else 'N/A'} - {self.created_at}"


class ChatHistory(models.Model):
    """Chat History - for Chat History"""
    company = models.ForeignKey('organization.Company', on_delete=models.CASCADE, related_name='chat_histories')
    user = models.ForeignKey('organization.CompanyUser', on_delete=models.CASCADE, related_name='chat_histories')
    category = models.ForeignKey(ChatCategory, on_delete=models.SET_NULL, null=True, blank=True, related_name='histories')
    title = models.CharField(max_length=200, null=True, blank=True)
    summary = models.TextField(null=True, blank=True)
    message_count = models.IntegerField(default=0)
    last_message_at = models.DateTimeField(null=True, blank=True)
    is_pinned = models.BooleanField(default=False)
    is_archived = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-last_message_at', '-created_at']
        indexes = [
            models.Index(fields=['company', 'user', 'created_at']),
            models.Index(fields=['category', 'is_archived']),
            models.Index(fields=['is_pinned', '-last_message_at']),
        ]

    def __str__(self):
        return f"{self.title or 'No Title'} - {self.user.user.username if self.user else 'N/A'}"


class SafetyReport(models.Model):
    """Safety Report - for Safety Reports in AI Assistant"""
    class ReportType(models.TextChoices):
        DAILY = 'daily', 'Daily'
        WEEKLY = 'weekly', 'Weekly'
        MONTHLY = 'monthly', 'Monthly'
        CUSTOM = 'custom', 'Custom'

    class ReportStatus(models.TextChoices):
        GENERATING = 'generating', 'Generating'
        COMPLETED = 'completed', 'Completed'
        FAILED = 'failed', 'Failed'

    company = models.ForeignKey('organization.Company', on_delete=models.CASCADE, related_name='safety_reports')
    user = models.ForeignKey('organization.CompanyUser', on_delete=models.SET_NULL, null=True, blank=True, related_name='requested_safety_reports')
    report_type = models.CharField(max_length=20, choices=ReportType.choices, default=ReportType.DAILY)
    report_date = models.DateField()
    title = models.CharField(max_length=200)
    summary = models.TextField()
    detailed_breakdown = models.JSONField(null=True, blank=True)
    total_events = models.IntegerField(default=0)
    employees_without_safety_glasses = models.IntegerField(default=0)
    unauthorized_entries = models.IntegerField(default=0)
    unusual_movements = models.IntegerField(default=0)
    emergency_alerts = models.IntegerField(default=0)
    report_file = models.FileField(upload_to='reports/safety/', null=True, blank=True)
    status = models.CharField(max_length=20, choices=ReportStatus.choices, default=ReportStatus.GENERATING)
    generated_at = models.DateTimeField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-report_date', '-created_at']
        indexes = [
            models.Index(fields=['company', 'report_date']),
            models.Index(fields=['report_type', 'status']),
            models.Index(fields=['user', 'created_at']),
        ]

    def __str__(self):
        return f"{self.title} - {self.report_date}"


class AIConversation(models.Model):
    """AI Conversation - for managing full conversations with AI Assistant"""
    company = models.ForeignKey('organization.Company', on_delete=models.CASCADE, related_name='ai_conversations')
    user = models.ForeignKey('organization.CompanyUser', on_delete=models.CASCADE, related_name='ai_conversations')
    title = models.CharField(max_length=200, null=True, blank=True)
    category = models.ForeignKey(ChatCategory, on_delete=models.SET_NULL, null=True, blank=True, related_name='conversations')
    context = models.JSONField(null=True, blank=True)
    total_messages = models.IntegerField(default=0)
    total_tokens = models.IntegerField(default=0)
    is_active = models.BooleanField(default=True)
    last_activity_at = models.DateTimeField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-last_activity_at', '-created_at']
        indexes = [
            models.Index(fields=['company', 'user', 'created_at']),
            models.Index(fields=['category', 'is_active']),
            models.Index(fields=['last_activity_at']),
        ]

    def __str__(self):
        return f"{self.title or 'No Title'} - {self.user.user.username if self.user else 'N/A'}"


class AIQuery(models.Model):
    """AI Queries - for saving user queries"""
    class QueryType(models.TextChoices):
        EMPLOYEE_LOCATION = 'employee_location', 'Employee Location'
        SAFETY_REPORT = 'safety_report', 'Safety Report'
        LATE_ARRIVAL = 'late_arrival', 'Late Arrival'
        CAMERA_ACTIVITY = 'camera_activity', 'Camera Activity'
        EVENT_QUERY = 'event_query', 'Event Query'
        GENERAL = 'general', 'General'

    company = models.ForeignKey('organization.Company', on_delete=models.CASCADE, related_name='ai_queries')
    user = models.ForeignKey('organization.CompanyUser', on_delete=models.CASCADE, related_name='ai_queries')
    conversation = models.ForeignKey(AIConversation, on_delete=models.CASCADE, related_name='queries', null=True, blank=True)
    query_type = models.CharField(max_length=30, choices=QueryType.choices, default=QueryType.GENERAL)
    query_text = models.TextField()
    response_text = models.TextField(null=True, blank=True)
    is_voice_query = models.BooleanField(default=False)
    entities_extracted = models.JSONField(null=True, blank=True)
    intent = models.CharField(max_length=100, null=True, blank=True)
    confidence_score = models.DecimalField(max_digits=5, decimal_places=2, null=True, blank=True)
    processing_time = models.DecimalField(max_digits=10, decimal_places=2, null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=['company', 'user', 'created_at']),
            models.Index(fields=['query_type', 'intent']),
            models.Index(fields=['conversation', 'created_at']),
        ]

    def __str__(self):
        return f"{self.get_query_type_display()} - {self.query_text[:50]}..."

