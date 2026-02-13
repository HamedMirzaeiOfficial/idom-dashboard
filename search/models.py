from django.db import models
from organization.models import Company, CompanyUser


class SearchTag(models.Model):
    """Search Tags Model - For Search Filters By Tag"""
    class TagType(models.TextChoices):
        PEOPLE = 'people', 'People'
        DATE = 'date', 'Date'
        LAST_CHECK_OUT = 'last_check_out', 'Last Check-Out'
        LAST_CHECK_IN = 'last_check_in', 'Last Check-In'
        TEAM = 'team', 'Team'
        DEPARTMENT = 'department', 'Department'
        STATUS = 'status', 'Status'
        FACE = 'face', 'Face'

    company = models.ForeignKey(Company, on_delete=models.CASCADE, related_name='search_tags')
    tag_type = models.CharField(max_length=30, choices=TagType.choices)
    name = models.CharField(max_length=100)
    hint_text = models.CharField(max_length=200, null=True, blank=True)
    search_field = models.CharField(max_length=100)  # Like 'name', 'employee_id', 'team'
    is_active = models.BooleanField(default=True)
    order = models.IntegerField(default=0)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['order', 'tag_type', 'name']
        indexes = [
            models.Index(fields=['company', 'tag_type']),
            models.Index(fields=['is_active', 'order']),
        ]

    def __str__(self):
        return f"{self.get_tag_type_display()} - {self.name}"


class SearchHistory(models.Model):
    """Search History Model - For Recent Searches"""
    class SearchType(models.TextChoices):
        NAME = 'name', 'Name'
        ID = 'id', 'ID'
        TEAM = 'team', 'Team'
        FACE = 'face', 'Face'
        DATE = 'date', 'Date'
        CHECK_IN = 'check_in', 'Check-In'
        CHECK_OUT = 'check_out', 'Check-Out'
        GENERAL = 'general', 'General'

    company = models.ForeignKey(Company, on_delete=models.CASCADE, related_name='search_histories')
    user = models.ForeignKey(CompanyUser, on_delete=models.CASCADE, related_name='search_histories', null=True, blank=True)
    search_query = models.CharField(max_length=500)
    search_type = models.CharField(max_length=20, choices=SearchType.choices, default=SearchType.GENERAL)
    tag = models.ForeignKey(SearchTag, on_delete=models.SET_NULL, null=True, blank=True, related_name='search_histories')
    result_count = models.IntegerField(default=0)
    is_successful = models.BooleanField(default=True)
    ip_address = models.GenericIPAddressField(null=True, blank=True)
    user_agent = models.TextField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=['company', 'user', '-created_at']),
            models.Index(fields=['search_type', '-created_at']),
            models.Index(fields=['tag', '-created_at']),
        ]

    def __str__(self):
        return f"{self.search_query} - {self.get_search_type_display()} - {self.created_at}"


class SavedSearch(models.Model):
    """Saved Searches Model - For Saving Common Searches"""
    company = models.ForeignKey(Company, on_delete=models.CASCADE, related_name='saved_searches')
    user = models.ForeignKey(CompanyUser, on_delete=models.CASCADE, related_name='saved_searches')
    name = models.CharField(max_length=200)
    search_query = models.CharField(max_length=500)
    search_filters = models.JSONField(default=dict)
    is_shared = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-updated_at']
        indexes = [
            models.Index(fields=['company', 'user']),
            models.Index(fields=['is_shared']),
        ]

    def __str__(self):
        return f"{self.name} - {self.user.user.username if self.user else 'Unknown'}"

