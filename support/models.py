from django.db import models
from django.contrib.auth import get_user_model

User = get_user_model()


class SupportTicketCategory(models.Model):
    """Support Ticket Category - for Support Ticket Categories"""
    company = models.ForeignKey('organization.Company', on_delete=models.CASCADE, related_name='support_categories', null=True, blank=True)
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
            models.Index(fields=['order']),
        ]
    def __str__(self):
        return f"{self.name} - {self.company.name}"


class SupportTicket(models.Model):
    """Support Ticket - for Support Tickets"""
    class TicketStatus(models.TextChoices):
        OPEN = 'open', 'Open'
        PENDING = 'pending', 'Pending'
        CLOSED = 'closed', 'Closed'
        RESOLVED = 'resolved', 'Resolved'

    class Priority(models.TextChoices):
        LOW = 'low', 'Low'
        MEDIUM = 'medium', 'Medium'
        HIGH = 'high', 'High'
        URGENT = 'urgent', 'Urgent'

    company = models.ForeignKey('organization.Company', on_delete=models.CASCADE, related_name='support_tickets', null=True, blank=True)
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='support_tickets', null=True, blank=True)
    ticket_id = models.CharField(max_length=50, unique=True)
    subject = models.CharField(max_length=500)
    category = models.ForeignKey(SupportTicketCategory, on_delete=models.SET_NULL, null=True, blank=True, related_name='tickets')
    description = models.TextField()
    status = models.CharField(max_length=20, choices=TicketStatus.choices, default=TicketStatus.OPEN)
    priority = models.CharField(max_length=20, choices=Priority.choices, default=Priority.MEDIUM, verbose_name='Priority')
    assigned_to = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True,related_name='assigned_tickets')
    unread_count = models.IntegerField(default=0)
    is_resolved = models.BooleanField(default=False)
    resolved_at = models.DateTimeField(null=True, blank=True)
    resolved_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True, related_name='resolved_tickets')
    closed_at = models.DateTimeField(null=True, blank=True)
    closed_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True, related_name='closed_tickets')
    last_updated = models.DateTimeField(auto_now=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-last_updated', '-created_at']
        indexes = [
            models.Index(fields=['company', 'user', 'status']),
            models.Index(fields=['status', '-last_updated']),
            models.Index(fields=['category', 'status']),
            models.Index(fields=['assigned_to', 'status']),
            models.Index(fields=['ticket_id']),
        ]

    def __str__(self):
        return f"{self.ticket_id} - {self.subject}"

    def save(self, *args, **kwargs):
        if not self.ticket_id:
            # Generate unique ticket ID
            import random
            self.ticket_id = f"#{random.randint(100000, 999999)}"
        super().save(*args, **kwargs)


class SupportTicketMessage(models.Model):
    """Support Ticket Message - for Support Ticket Messages"""
    class MessageType(models.TextChoices):
        USER = 'user', 'User'
        SUPPORT = 'support', 'Support'
        SYSTEM = 'system', 'System'

    ticket = models.ForeignKey(SupportTicket, on_delete=models.CASCADE, related_name='messages', null=True, blank=True)
    sender = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True, related_name='sent_ticket_messages')
    message_type = models.CharField(max_length=20, choices=MessageType.choices, default=MessageType.USER)
    content = models.TextField()
    is_read = models.BooleanField(default=False)
    read_at = models.DateTimeField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['created_at']
        indexes = [
            models.Index(fields=['ticket', 'created_at']),
            models.Index(fields=['sender', 'is_read']),
            models.Index(fields=['message_type', 'created_at']),
        ]

    def __str__(self):
        return f"Message - {self.ticket.ticket_id} - {self.created_at}"


class SupportTicketAttachment(models.Model):
    """Support Ticket Attachment - for Support Ticket Attachments"""
    ticket = models.ForeignKey(SupportTicket, on_delete=models.CASCADE, related_name='attachments', null=True, blank=True)
    message = models.ForeignKey(SupportTicketMessage, on_delete=models.CASCADE, null=True, blank=True, related_name='attachments')
    file = models.FileField(upload_to='support/attachments/')
    file_name = models.CharField(max_length=500)
    file_size = models.IntegerField()
    file_type = models.CharField(max_length=100)
    is_uploaded = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=['ticket', '-created_at']),
            models.Index(fields=['message']),
        ]

    def __str__(self):
        return f"{self.file_name} - {self.ticket.ticket_id}"


class SupportTicketActivity(models.Model):
    """Support Ticket Activity - for Support Ticket Activities"""
    class ActivityType(models.TextChoices):
        CREATED = 'created', 'Created'
        UPDATED = 'updated', 'Updated'
        STATUS_CHANGED = 'status_changed', 'Status Changed'
        ASSIGNED = 'assigned', 'Assigned'
        RESOLVED = 'resolved', 'Resolved'
        CLOSED = 'closed', 'Closed'
        REOPENED = 'reopened', 'Reopened'
        DELETED = 'deleted', 'Deleted'
        MESSAGE_ADDED = 'message_added', 'Message Added'
        ATTACHMENT_ADDED = 'attachment_added', 'Attachment Added'

    ticket = models.ForeignKey(SupportTicket, on_delete=models.CASCADE, related_name='activities')
    user = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True, related_name='ticket_activities')
    activity_type = models.CharField(max_length=30, choices=ActivityType.choices)
    description = models.TextField(null=True, blank=True)
    metadata = models.JSONField(default=dict, null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=['ticket', '-created_at']),
            models.Index(fields=['user', '-created_at']),
            models.Index(fields=['activity_type', '-created_at']),
        ]

    def __str__(self):
        return f"{self.get_activity_type_display()} - {self.ticket.ticket_id}"

