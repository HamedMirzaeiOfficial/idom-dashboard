from django.contrib import admin
from .models import (
    SupportTicketCategory, SupportTicket,
    SupportTicketMessage, SupportTicketAttachment,
    SupportTicketActivity
)


@admin.register(SupportTicketCategory)
class SupportTicketCategoryAdmin(admin.ModelAdmin):
    list_display = ('name', 'company', 'order', 'is_active')
    list_filter = ('company', 'is_active')
    search_fields = ('name', 'slug', 'description')
    ordering = ('order', 'name')
    prepopulated_fields = {'slug': ('name',)}
    readonly_fields = ('created_at', 'updated_at')


@admin.register(SupportTicket)
class SupportTicketAdmin(admin.ModelAdmin):
    list_display = ('ticket_id', 'subject', 'company', 'status', 'priority', 'assigned_to', 'last_updated')
    list_filter = ('company', 'status', 'priority', 'category')
    search_fields = ('ticket_id', 'subject', 'description', 'user__username')
    ordering = ('-last_updated',)
    raw_id_fields = ('company', 'user', 'category', 'assigned_to', 'resolved_by', 'closed_by')
    readonly_fields = ('ticket_id', 'resolved_at', 'closed_at', 'created_at', 'last_updated')
    list_select_related = ('company', 'user', 'assigned_to')


@admin.register(SupportTicketMessage)
class SupportTicketMessageAdmin(admin.ModelAdmin):
    list_display = ('ticket', 'sender', 'message_type', 'is_read', 'created_at')
    list_filter = ('message_type', 'is_read')
    search_fields = ('content', 'sender__username')
    ordering = ('created_at',)
    raw_id_fields = ('ticket', 'sender')
    readonly_fields = ('read_at', 'created_at')


@admin.register(SupportTicketAttachment)
class SupportTicketAttachmentAdmin(admin.ModelAdmin):
    list_display = ('file_name', 'ticket', 'file_type', 'file_size', 'is_uploaded', 'created_at')
    list_filter = ('is_uploaded', 'file_type')
    search_fields = ('file_name',)
    ordering = ('-created_at',)
    raw_id_fields = ('ticket', 'message')
    readonly_fields = ('created_at',)


@admin.register(SupportTicketActivity)
class SupportTicketActivityAdmin(admin.ModelAdmin):
    list_display = ('ticket', 'activity_type', 'user', 'created_at')
    list_filter = ('activity_type',)
    search_fields = ('ticket__ticket_id', 'description')
    ordering = ('-created_at',)
    raw_id_fields = ('ticket', 'user')
    readonly_fields = ('created_at',)
