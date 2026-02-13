from django.db import models


class DetectionLog(models.Model):
    """Detection Log - for chart Employees Detection Trend"""
    company = models.ForeignKey('organization.Company', on_delete=models.CASCADE, related_name='detection_logs')
    detection_time = models.DateTimeField()
    detected_count = models.IntegerField()
    time_slot = models.CharField(max_length=50, null=True, blank=True)  # example "08:00-10:00"
    site = models.ForeignKey('organization.Site', on_delete=models.SET_NULL, null=True, blank=True, related_name='detection_logs')
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-detection_time']
        indexes = [
            models.Index(fields=['company', 'detection_time']),
            models.Index(fields=['detection_time']),
            models.Index(fields=['site', 'detection_time']),
        ]

    def __str__(self):
        return f"{self.company.name} - {self.detected_count} detected at {self.detection_time}"


class TeamAttendanceComparison(models.Model):
    """Team Attendance Comparison - for chart Team & Site Attendance Comparison"""
    company = models.ForeignKey('organization.Company', on_delete=models.CASCADE, related_name='team_attendance_comparisons')
    team = models.ForeignKey('organization.Team', on_delete=models.CASCADE, related_name='attendance_comparisons')
    comparison_date = models.DateField()
    on_time_count = models.IntegerField(default=0)
    late_arrival_count = models.IntegerField(default=0)
    absent_count = models.IntegerField(default=0)
    total_employees = models.IntegerField(default=0)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        unique_together = ['company', 'team', 'comparison_date']
        ordering = ['-comparison_date', 'team']
        indexes = [
            models.Index(fields=['company', 'comparison_date']),
            models.Index(fields=['team', 'comparison_date']),
        ]

    def __str__(self):
        return f"{self.team.name} - {self.comparison_date}"


class SiteAttendanceComparison(models.Model):
    """Site Attendance Comparison - for chart Site Attendance Comparison"""
    company = models.ForeignKey('organization.Company', on_delete=models.CASCADE, related_name='site_attendance_comparisons')
    site = models.ForeignKey('organization.Site', on_delete=models.CASCADE, related_name='attendance_comparisons')
    comparison_date = models.DateField()
    on_time_count = models.IntegerField(default=0)
    late_arrival_count = models.IntegerField(default=0)
    absent_count = models.IntegerField(default=0)
    total_employees = models.IntegerField(default=0)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        unique_together = ['company', 'site', 'comparison_date']
        ordering = ['-comparison_date', 'site']
        indexes = [
            models.Index(fields=['company', 'comparison_date']),
            models.Index(fields=['site', 'comparison_date']),
        ]

    def __str__(self):
        return f"{self.site.name} - {self.comparison_date}"


class AttendanceBehaviorHeatmap(models.Model):
    """Attendance Behavior Heatmap - for chart Attendance Behavior Heatmap"""
    class BehaviorType(models.TextChoices):
        LATE_ARRIVAL = 'late_arrival', 'Late Arrival'
        ABSENCE = 'absence', 'Absence'

    company = models.ForeignKey('organization.Company', on_delete=models.CASCADE, related_name='attendance_heatmaps')
    behavior_type = models.CharField(max_length=20, choices=BehaviorType.choices)
    date = models.DateField()
    day_of_week = models.IntegerField()  # 0=Monday, 6=Sunday
    time_slot = models.CharField(max_length=50)  # example "08:00", "10:00", "12:00"
    count = models.IntegerField(default=0)
    intensity_level = models.IntegerField(default=0)  # 0-5 for color coding
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        unique_together = ['company', 'behavior_type', 'date', 'day_of_week', 'time_slot']
        ordering = ['-date', 'day_of_week', 'time_slot']
        indexes = [
            models.Index(fields=['company', 'behavior_type', 'date']),
            models.Index(fields=['date', 'day_of_week', 'time_slot']),
        ]

    def __str__(self):
        return f"{self.get_behavior_type_display()} - {self.date} - {self.time_slot}"


class DailyAttendanceSummary(models.Model):
    """Daily Attendance Summary - for chart Daily Attendance Summary"""
    company = models.ForeignKey('organization.Company', on_delete=models.CASCADE, related_name='daily_attendance_summaries')
    summary_date = models.DateField(unique=True)
    total_late_arrival = models.IntegerField(default=0)
    total_absence = models.IntegerField(default=0)
    late_arrival_change = models.IntegerField(default=0)  # positive or negative
    absence_change = models.IntegerField(default=0)  # positive or negative
    late_arrival_change_percent = models.DecimalField(max_digits=5, decimal_places=2, default=0)
    absence_change_percent = models.DecimalField(max_digits=5, decimal_places=2, default=0)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-summary_date']
        indexes = [
            models.Index(fields=['company', 'summary_date']),
            models.Index(fields=['summary_date']),
        ]

    def __str__(self):
        return f"{self.company.name} - {self.summary_date}"


class ShiftCompliance(models.Model):
    """Shift Compliance - for chart Shift Compliance Overview"""
    company = models.ForeignKey('organization.Company', on_delete=models.CASCADE, related_name='shift_compliances')
    compliance_date = models.DateField()
    time_slot = models.CharField(max_length=50)  # example "08:00-10:00"
    late_arrival_count = models.IntegerField(default=0)
    on_time_count = models.IntegerField(default=0)
    off_shift_count = models.IntegerField(default=0)
    total_count = models.IntegerField(default=0)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        unique_together = ['company', 'compliance_date', 'time_slot']
        ordering = ['-compliance_date', 'time_slot']
        indexes = [
            models.Index(fields=['company', 'compliance_date']),
            models.Index(fields=['compliance_date', 'time_slot']),
        ]

    def __str__(self):
        return f"{self.company.name} - {self.compliance_date} - {self.time_slot}"


class AttendanceTrend(models.Model):
    """Attendance Trend - for chart Attendance Trend Analysis"""
    class TrendType(models.TextChoices):
        LATE_ARRIVAL = 'late_arrival', 'Late Arrival'
        EARLY_LEAVE = 'early_leave', 'Early Leave'
        OVERTIME = 'overtime', 'Overtime'

    company = models.ForeignKey('organization.Company', on_delete=models.CASCADE, related_name='attendance_trends')
    trend_date = models.DateField()
    day_of_week = models.IntegerField()  # 0=Monday, 6=Sunday
    trend_type = models.CharField(max_length=20, choices=TrendType.choices)
    count = models.IntegerField(default=0)
    hours = models.DecimalField(max_digits=5, decimal_places=2, default=0, null=True, blank=True)  # for Overtime
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        unique_together = ['company', 'trend_date', 'trend_type']
        ordering = ['-trend_date', 'day_of_week']
        indexes = [
            models.Index(fields=['company', 'trend_date']),
            models.Index(fields=['trend_type', 'trend_date']),
            models.Index(fields=['day_of_week', 'trend_date']),
        ]

    def __str__(self):
        return f"{self.get_trend_type_display()} - {self.trend_date} - {self.count}"


class WeeklyTrend(models.Model):
    """Weekly Trend - for chart 12-Week Lateness & Overtime Trend"""
    class TrendType(models.TextChoices):
        LATENESS = 'lateness', 'Late'
        OVERTIME = 'overtime', 'Overtime'

    company = models.ForeignKey('organization.Company', on_delete=models.CASCADE, related_name='weekly_trends')
    week_number = models.IntegerField()  # 1 to 12
    week_start_date = models.DateField()
    week_end_date = models.DateField()
    trend_type = models.CharField(max_length=20, choices=TrendType.choices)
    lateness_count = models.IntegerField(default=0, null=True, blank=True)  # for Late
    lateness_hours = models.DecimalField(max_digits=5, decimal_places=2, default=0, null=True, blank=True)
    overtime_hours = models.DecimalField(max_digits=5, decimal_places=2, default=0, null=True, blank=True)  # for Overtime
    value = models.DecimalField(max_digits=8, decimal_places=2, default=0)  # total value for chart
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        unique_together = ['company', 'week_number', 'trend_type']
        ordering = ['week_number']
        indexes = [
            models.Index(fields=['company', 'week_number']),
            models.Index(fields=['trend_type', 'week_number']),
        ]

    def __str__(self):
        return f"{self.get_trend_type_display()} - Week {self.week_number} - {self.value}"


class ClockInFunnel(models.Model):
    """Clock In Funnel - for chart Clock-In Success Funnel"""
    company = models.ForeignKey('organization.Company', on_delete=models.CASCADE, related_name='clock_in_funnels')
    funnel_date = models.DateField()
    clock_in_attempts = models.IntegerField(default=0)
    successful_clock_ins = models.IntegerField(default=0)
    manual_approvals_required = models.IntegerField(default=0)
    failed_attempts = models.IntegerField(default=0)
    success_rate = models.DecimalField(max_digits=5, decimal_places=2, default=0)
    approval_rate = models.DecimalField(max_digits=5, decimal_places=2, default=0)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        unique_together = ['company', 'funnel_date']
        ordering = ['-funnel_date']
        indexes = [
            models.Index(fields=['company', 'funnel_date']),
            models.Index(fields=['funnel_date']),
        ]

    def __str__(self):
        return f"{self.company.name} - {self.funnel_date} - {self.clock_in_attempts} attempts"

    def save(self, *args, **kwargs):
        # automatic calculation of rates
        if self.clock_in_attempts > 0:
            self.success_rate = (self.successful_clock_ins / self.clock_in_attempts) * 100
            self.approval_rate = (self.manual_approvals_required / self.successful_clock_ins) * 100 if self.successful_clock_ins > 0 else 0
        super().save(*args, **kwargs)

