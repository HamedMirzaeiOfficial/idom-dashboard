from django.contrib import admin
from .models import (
    DetectionLog, TeamAttendanceComparison, SiteAttendanceComparison,
    AttendanceBehaviorHeatmap, DailyAttendanceSummary, ShiftCompliance,
    AttendanceTrend, WeeklyTrend, ClockInFunnel
)


@admin.register(DetectionLog)
class DetectionLogAdmin(admin.ModelAdmin):
    list_display = ('company', 'site', 'detected_count', 'time_slot', 'detection_time')
    list_filter = ('company', 'site')
    search_fields = ('company__name', 'site__name')
    ordering = ('-detection_time',)
    raw_id_fields = ('company', 'site')
    readonly_fields = ('created_at',)


@admin.register(TeamAttendanceComparison)
class TeamAttendanceComparisonAdmin(admin.ModelAdmin):
    list_display = ('company', 'team', 'comparison_date', 'on_time_count', 'late_arrival_count', 'absent_count')
    list_filter = ('company', 'comparison_date')
    search_fields = ('team__name',)
    ordering = ('-comparison_date',)
    raw_id_fields = ('company', 'team')
    readonly_fields = ('created_at', 'updated_at')


@admin.register(SiteAttendanceComparison)
class SiteAttendanceComparisonAdmin(admin.ModelAdmin):
    list_display = ('company', 'site', 'comparison_date', 'on_time_count', 'late_arrival_count', 'absent_count')
    list_filter = ('company', 'comparison_date')
    search_fields = ('site__name',)
    ordering = ('-comparison_date',)
    raw_id_fields = ('company', 'site')
    readonly_fields = ('created_at', 'updated_at')


@admin.register(AttendanceBehaviorHeatmap)
class AttendanceBehaviorHeatmapAdmin(admin.ModelAdmin):
    list_display = ('company', 'behavior_type', 'date', 'day_of_week', 'time_slot', 'count', 'intensity_level')
    list_filter = ('company', 'behavior_type', 'day_of_week')
    search_fields = ('time_slot',)
    ordering = ('-date', 'day_of_week', 'time_slot')
    raw_id_fields = ('company',)
    readonly_fields = ('created_at', 'updated_at')


@admin.register(DailyAttendanceSummary)
class DailyAttendanceSummaryAdmin(admin.ModelAdmin):
    list_display = ('company', 'summary_date', 'total_late_arrival', 'total_absence', 'late_arrival_change', 'absence_change')
    list_filter = ('company', 'summary_date')
    ordering = ('-summary_date',)
    raw_id_fields = ('company',)
    readonly_fields = ('created_at', 'updated_at')


@admin.register(ShiftCompliance)
class ShiftComplianceAdmin(admin.ModelAdmin):
    list_display = ('company', 'compliance_date', 'time_slot', 'on_time_count', 'late_arrival_count', 'off_shift_count')
    list_filter = ('company', 'compliance_date')
    search_fields = ('time_slot',)
    ordering = ('-compliance_date', 'time_slot')
    raw_id_fields = ('company',)
    readonly_fields = ('created_at', 'updated_at')


@admin.register(AttendanceTrend)
class AttendanceTrendAdmin(admin.ModelAdmin):
    list_display = ('company', 'trend_type', 'trend_date', 'day_of_week', 'count', 'hours')
    list_filter = ('company', 'trend_type', 'day_of_week')
    ordering = ('-trend_date',)
    raw_id_fields = ('company',)
    readonly_fields = ('created_at', 'updated_at')


@admin.register(WeeklyTrend)
class WeeklyTrendAdmin(admin.ModelAdmin):
    list_display = ('company', 'week_number', 'trend_type', 'value', 'lateness_count', 'overtime_hours')
    list_filter = ('company', 'trend_type')
    ordering = ('week_number',)
    raw_id_fields = ('company',)
    readonly_fields = ('created_at', 'updated_at')


@admin.register(ClockInFunnel)
class ClockInFunnelAdmin(admin.ModelAdmin):
    list_display = ('company', 'funnel_date', 'clock_in_attempts', 'successful_clock_ins', 'failed_attempts', 'success_rate')
    list_filter = ('company', 'funnel_date')
    ordering = ('-funnel_date',)
    raw_id_fields = ('company',)
    readonly_fields = ('success_rate', 'approval_rate', 'created_at', 'updated_at')
