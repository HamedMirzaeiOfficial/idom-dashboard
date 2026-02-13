from django.db import models


class ReportCategory(models.Model):
    """Report Categories - for Report Categories"""
    class CategoryType(models.TextChoices):
        ATTENDANCE = 'attendance', 'Attendance'
        EVENTS = 'events', 'Events'
        EMPLOYEES = 'employees', 'Employees'
        CAMERAS = 'cameras', 'Cameras'
        SAFETY = 'safety', 'Safety'
        EXCEPTIONS = 'exceptions', 'Exceptions'
        PERFORMANCE = 'performance', 'Performance'

    company = models.ForeignKey('organization.Company', on_delete=models.CASCADE, related_name='report_categories')
    category_type = models.CharField(max_length=30, choices=CategoryType.choices)
    name = models.CharField(max_length=200)
    description = models.TextField(null=True, blank=True)
    order = models.IntegerField(default=0)
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        unique_together = ['company', 'category_type']
        ordering = ['order', 'category_type']
        indexes = [
            models.Index(fields=['company', 'is_active']),
            models.Index(fields=['category_type']),
        ]

    def __str__(self):
        return f"{self.get_category_type_display()} - {self.company.name}"


class Report(models.Model):
    """Report - for Reports"""
    company = models.ForeignKey('organization.Company', on_delete=models.CASCADE, related_name='reports')
    report_id = models.CharField(max_length=50)
    name = models.CharField(max_length=200)
    description = models.TextField(null=True, blank=True)
    category = models.ForeignKey(ReportCategory, on_delete=models.SET_NULL, null=True, blank=True, related_name='reports')
    report_type = models.CharField(max_length=30, null=True, blank=True)
    is_active = models.BooleanField(default=True)
    order = models.IntegerField(default=0)
    view_name = models.CharField(max_length=100, null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        unique_together = ['company', 'report_id']
        ordering = ['category', 'order', 'name']
        indexes = [
            models.Index(fields=['company', 'category', 'is_active']),
            models.Index(fields=['report_id']),
            models.Index(fields=['report_type']),
        ]

    def __str__(self):
        return f"{self.report_id} - {self.name} ({self.category.get_category_type_display() if self.category else 'No Category'})"


class ReportFilter(models.Model):
    """Report Filters - for Filters in Reports"""
    class FilterType(models.TextChoices):
        DEPARTMENTS = 'departments', 'Departments'
        WORKING_COMPANY = 'working_company', 'Working Company'
        COMPANY_WPS = 'company_wps', 'Company(WPS)'
        DESIGNATION = 'designation', 'Designation'
        VISA_DESIGNATION = 'visa_designation', 'Visa Designation'
        NATIONALITY = 'nationality', 'Nationality'
        RELIGION = 'religion', 'Religion'
        GRADE = 'grade', 'Grade'
        REPORTING_TO = 'reporting_to', 'Reporting To'
        CONTRACT_TYPE = 'contract_type', 'Contract Type'
        CATEGORY = 'category', 'Category'
        JOB_CATEGORY = 'job_category', 'Job Category'
        EMPLOYEE_SHIFT = 'employee_shift', 'Employee Shift'
        WORKING_LOCATION = 'working_location', 'Working Location'
        PROJECT = 'project', 'Project'
        PAY_GROUP = 'pay_group', 'Pay Group'
        JDID_VACANCY = 'jdid_vacancy', 'JDID/Vacancy'
        DISBURSEMENT = 'disbursement', 'Disbursement'
        EMPLOYEE_CODE = 'employee_code', 'Employee Code'
        FULL_NAME = 'full_name', 'Full name'
        DATE_RANGE = 'date_range', 'Date Range'
        FROM_DATE = 'from_date', 'From Date'
        TO_DATE = 'to_date', 'To Date'

    company = models.ForeignKey('organization.Company', on_delete=models.CASCADE, related_name='report_filters')
    report = models.ForeignKey(Report, on_delete=models.CASCADE, related_name='filters', null=True, blank=True)
    filter_type = models.CharField(max_length=30, choices=FilterType.choices)
    filter_value = models.JSONField(null=True, blank=True)
    is_active = models.BooleanField(default=True)
    order = models.IntegerField(default=0)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        indexes = [
            models.Index(fields=['company', 'report', 'filter_type']),
            models.Index(fields=['is_active', 'order']),
        ]

    def __str__(self):
        return f"{self.get_filter_type_display()} - {self.report.name if self.report else 'Global'}"


class ReportExecution(models.Model):
    """Report Execution - for Saving Execution Parameters and Results"""
    class Status(models.TextChoices):
        PENDING = 'pending', 'Pending'
        RUNNING = 'running', 'Running'
        COMPLETED = 'completed', 'Completed'
        FAILED = 'failed', 'Failed'
        CANCELLED = 'cancelled', 'Cancelled'

    company = models.ForeignKey('organization.Company', on_delete=models.CASCADE, related_name='report_executions')
    report = models.ForeignKey(Report, on_delete=models.CASCADE, related_name='executions')
    user = models.ForeignKey('organization.CompanyUser', on_delete=models.SET_NULL, null=True, blank=True, related_name='executed_reports')
    status = models.CharField(max_length=20, choices=Status.choices, default=Status.PENDING)
    parameters = models.JSONField(default=dict, null=True, blank=True)
    result_data = models.JSONField(null=True, blank=True)
    result_file = models.FileField(upload_to='reports/results/', null=True, blank=True)
    error_message = models.TextField(null=True, blank=True)
    execution_time = models.DecimalField(max_digits=10, decimal_places=3, null=True, blank=True)
    started_at = models.DateTimeField(null=True, blank=True)
    completed_at = models.DateTimeField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=['company', 'report', 'status', '-created_at']),
            models.Index(fields=['user', '-created_at']),
            models.Index(fields=['status', 'started_at']),
        ]

    def __str__(self):
        return f"{self.report.name} - {self.get_status_display()} - {self.created_at}"


class ReportTemplate(models.Model):
    """Report Templates - for Customizing Report Display"""
    company = models.ForeignKey('organization.Company', on_delete=models.CASCADE, related_name='report_templates')
    report = models.ForeignKey(Report, on_delete=models.CASCADE, related_name='templates')
    name = models.CharField(max_length=200)
    template_type = models.CharField(max_length=50, help_text='example: pdf, excel, html, json')
    template_content = models.TextField(null=True, blank=True)
    is_default = models.BooleanField(default=False)
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        indexes = [
            models.Index(fields=['company', 'report', 'is_default']),
            models.Index(fields=['template_type', 'is_active']),
        ]

    def __str__(self):
        return f"{self.report.name} - {self.name} ({self.template_type})"


class ReportSchedule(models.Model):
    """Report Schedules - for Automatic Report Execution"""
    class ScheduleType(models.TextChoices):
        DAILY = 'daily', 'Daily'
        WEEKLY = 'weekly', 'Weekly'
        MONTHLY = 'monthly', 'Monthly'
        CUSTOM = 'custom', 'Custom'

    company = models.ForeignKey('organization.Company', on_delete=models.CASCADE, related_name='report_schedules')
    report = models.ForeignKey(Report, on_delete=models.CASCADE, related_name='schedules')
    name = models.CharField(max_length=200)
    schedule_type = models.CharField(max_length=20, choices=ScheduleType.choices)
    cron_expression = models.CharField(max_length=100, null=True, blank=True, help_text='For custom scheduling')
    next_run_at = models.DateTimeField(null=True, blank=True)
    is_active = models.BooleanField(default=True)
    last_run_at = models.DateTimeField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        indexes = [
            models.Index(fields=['company', 'report', 'is_active']),
            models.Index(fields=['next_run_at', 'is_active']),
        ]

    def __str__(self):
        return f"{self.report.name} - {self.get_schedule_type_display()}"
