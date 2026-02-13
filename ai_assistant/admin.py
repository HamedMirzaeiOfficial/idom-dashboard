from django.contrib import admin
from .models import (
    ChatCategory, ChatMessage, ChatHistory,
    SafetyReport, AIConversation, AIQuery
)


@admin.register(ChatCategory)
class ChatCategoryAdmin(admin.ModelAdmin):
    list_display = ('name', 'company', 'order', 'is_active', 'created_at')
    list_filter = ('company', 'is_active')
    search_fields = ('name', 'slug', 'description')
    ordering = ('order', 'name')
    prepopulated_fields = {'slug': ('name',)}
    readonly_fields = ('created_at', 'updated_at')


@admin.register(ChatMessage)
class ChatMessageAdmin(admin.ModelAdmin):
    list_display = ('id', 'company', 'user', 'message_type', 'status', 'input_method', 'created_at')
    list_filter = ('company', 'message_type', 'status', 'input_method')
    search_fields = ('query_text', 'response_text', 'user__user__username')
    ordering = ('-created_at',)
    raw_id_fields = ('company', 'user', 'category')
    readonly_fields = ('processing_time', 'tokens_used', 'created_at', 'updated_at')
    list_select_related = ('company', 'user', 'category')


@admin.register(ChatHistory)
class ChatHistoryAdmin(admin.ModelAdmin):
    list_display = ('title', 'company', 'user', 'message_count', 'is_pinned', 'is_archived', 'last_message_at')
    list_filter = ('company', 'is_pinned', 'is_archived')
    search_fields = ('title', 'summary', 'user__user__username')
    ordering = ('-last_message_at', '-created_at')
    raw_id_fields = ('company', 'user', 'category')
    readonly_fields = ('message_count', 'last_message_at', 'created_at', 'updated_at')


@admin.register(SafetyReport)
class SafetyReportAdmin(admin.ModelAdmin):
    list_display = ('title', 'company', 'report_type', 'report_date', 'status', 'total_events')
    list_filter = ('company', 'report_type', 'status')
    search_fields = ('title', 'summary')
    ordering = ('-report_date',)
    raw_id_fields = ('company', 'user')
    readonly_fields = ('generated_at', 'created_at', 'updated_at')


@admin.register(AIConversation)
class AIConversationAdmin(admin.ModelAdmin):
    list_display = ('title', 'company', 'user', 'total_messages', 'total_tokens', 'is_active', 'last_activity_at')
    list_filter = ('company', 'is_active')
    search_fields = ('title', 'user__user__username')
    ordering = ('-last_activity_at', '-created_at')
    raw_id_fields = ('company', 'user', 'category')
    readonly_fields = ('total_messages', 'total_tokens', 'last_activity_at', 'created_at', 'updated_at')


@admin.register(AIQuery)
class AIQueryAdmin(admin.ModelAdmin):
    list_display = ('query_type', 'company', 'user', 'confidence_score', 'created_at')
    list_filter = ('company', 'query_type', 'intent')
    search_fields = ('query_text', 'response_text')
    ordering = ('-created_at',)
    raw_id_fields = ('company', 'user', 'conversation')
    readonly_fields = ('processing_time', 'confidence_score', 'created_at', 'updated_at')
