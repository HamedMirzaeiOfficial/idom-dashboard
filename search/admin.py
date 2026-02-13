from django.contrib import admin
from django.contrib.admin.decorators import register
from .models import SearchTag, SearchHistory, SavedSearch


# ---------------------------------------------------------------------
# Search Tag
# ---------------------------------------------------------------------
@register(SearchTag)
class SearchTagAdmin(admin.ModelAdmin):
    list_display = ('name', 'tag_type', 'company', 'search_field', 'is_active', 'order', 'created_at')
    list_filter = ('tag_type', 'is_active', 'company', 'created_at')
    search_fields = ('name', 'hint_text', 'search_field')
    raw_id_fields = ('company',)
    ordering = ('order', 'tag_type', 'name')
    readonly_fields = ('created_at', 'updated_at')
    fieldsets = (
        ('Basic Information', {'fields': ('company', 'name', 'tag_type', 'hint_text')}),
        ('Search Configuration', {'fields': ('search_field', 'is_active', 'order')}),
        ('Timestamps', {'fields': ('created_at', 'updated_at'), 'classes': ('collapse',)}),
    )


# ---------------------------------------------------------------------
# Search History
# ---------------------------------------------------------------------
@register(SearchHistory)
class SearchHistoryAdmin(admin.ModelAdmin):
    list_display = ('search_query', 'search_type', 'company', 'user', 'tag', 'result_count', 'is_successful', 'created_at')
    list_filter = ('search_type', 'is_successful', 'company', 'created_at')
    search_fields = ('search_query', 'user__user__username', 'user__user__first_name', 'user__user__last_name', 'ip_address')
    raw_id_fields = ('company', 'user', 'tag')
    ordering = ('-created_at',)
    readonly_fields = ('created_at',)
    date_hierarchy = 'created_at'
    fieldsets = (
        ('Search Information', {'fields': ('company', 'user', 'search_query', 'search_type', 'tag')}),
        ('Results', {'fields': ('result_count', 'is_successful')}),
        ('Metadata', {'fields': ('ip_address', 'user_agent'), 'classes': ('collapse',)}),
        ('Timestamps', {'fields': ('created_at',), 'classes': ('collapse',)}),
    )


# ---------------------------------------------------------------------
# Saved Search
# ---------------------------------------------------------------------
@register(SavedSearch)
class SavedSearchAdmin(admin.ModelAdmin):
    list_display = ('name', 'company', 'user', 'is_shared', 'created_at', 'updated_at')
    list_filter = ('is_shared', 'company', 'created_at', 'updated_at')
    search_fields = ('name', 'search_query', 'user__user__username', 'user__user__first_name', 'user__user__last_name')
    raw_id_fields = ('company', 'user')
    ordering = ('-updated_at',)
    readonly_fields = ('created_at', 'updated_at')
    fieldsets = (
        ('Basic Information', {'fields': ('company', 'user', 'name')}),
        ('Search Configuration', {'fields': ('search_query', 'search_filters')}),
        ('Sharing', {'fields': ('is_shared',)}),
        ('Timestamps', {'fields': ('created_at', 'updated_at'), 'classes': ('collapse',)}),
    )
