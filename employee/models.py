"""
Employee-related models for Dashboard functionality
Note: Employee model is now in organization.models
"""
from django.db import models
from django.contrib.auth import get_user_model
from django.core.validators import RegexValidator
from organization.models import Company, Employee

# Forward reference for Team and Site
# Team and Site are defined in organization.models

User = get_user_model()

phone_validator = RegexValidator(
    regex=r'^\+?1?\d{9,15}$',
    message="Phone number must be in correct format."
)

# Employee model moved to organization.models


class Attendance(models.Model):
    """Attendance Model"""
    class AttendanceType(models.TextChoices):
        CHECK_IN = 'check_in', 'Check In'
        CHECK_OUT = 'check_out', 'Check Out'
        BREAK_START = 'break_start', 'Break Start'
        BREAK_END = 'break_end', 'Break End'

    class Status(models.TextChoices):
        ON_TIME = 'on_time', 'On Time'
        LATE = 'late', 'Late'
        EARLY = 'early', 'Early'
        ABSENT = 'absent', 'Absent'

    company = models.ForeignKey(Company, on_delete=models.CASCADE, related_name='attendances')
    employee = models.ForeignKey(Employee, on_delete=models.CASCADE, related_name='attendances')
    attendance_date = models.DateField()
    check_in_time = models.DateTimeField(null=True, blank=True)
    check_out_time = models.DateTimeField(null=True, blank=True)
    break_start_time = models.DateTimeField(null=True, blank=True)
    break_end_time = models.DateTimeField(null=True, blank=True)
    total_work_hours = models.DecimalField(max_digits=5, decimal_places=2, null=True, blank=True)
    overtime_hours = models.DecimalField(max_digits=5, decimal_places=2, default=0)
    status = models.CharField(max_length=20, choices=Status.choices, default=Status.ON_TIME)
    lateness_minutes = models.IntegerField(default=0)
    camera = models.ForeignKey('camera.Camera', on_delete=models.SET_NULL, null=True, blank=True, related_name='attendances')
    notes = models.TextField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        unique_together = ['employee', 'attendance_date']
        ordering = ['-attendance_date', '-check_in_time']
        indexes = [
            models.Index(fields=['company', 'attendance_date']),
            models.Index(fields=['employee', 'attendance_date']),
            models.Index(fields=['status']),
        ]

    def __str__(self):
        return f"{self.employee.full_name} - {self.attendance_date.strftime('%Y-%m-%d')}"


class PerformanceMetrics(models.Model):
    """Performance Metrics Model - For Dashboard"""
    company = models.ForeignKey(Company, on_delete=models.CASCADE, related_name='performance_metrics', verbose_name='شرکت')
    employee = models.ForeignKey(Employee, on_delete=models.CASCADE, related_name='performance_metrics', verbose_name='کارمند')
    metric_date = models.DateField()
    avg_presence = models.DecimalField(max_digits=5, decimal_places=2, default=0)
    avg_lateness = models.DecimalField(max_digits=5, decimal_places=2, default=0)
    total_overtime = models.DecimalField(max_digits=8, decimal_places=2, default=0)
    attendance_rate = models.DecimalField(max_digits=5, decimal_places=2, default=0)
    punctuality_score = models.DecimalField(max_digits=5, decimal_places=2, default=0)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        unique_together = ['employee', 'metric_date']
        ordering = ['-metric_date']
        indexes = [
            models.Index(fields=['company', 'metric_date']),
            models.Index(fields=['employee', 'metric_date']),
        ]

    def __str__(self):
        return f"{self.employee.full_name} - {self.metric_date.strftime('%Y-%m-%d')}"


class TimeAttendanceSummary(models.Model):
    """Time Attendance Summary - For Dashboard"""
    company = models.ForeignKey(Company, on_delete=models.CASCADE, related_name='time_attendance_summaries')
    summary_date = models.DateField()
    total_employees = models.IntegerField(default=0)
    present_count = models.IntegerField(default=0)
    absent_count = models.IntegerField(default=0)
    total_overtime_hours = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    attendance_rate = models.DecimalField(max_digits=5, decimal_places=2, default=0)
    avg_lateness = models.DecimalField(max_digits=5, decimal_places=2, default=0)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        unique_together = ['company', 'summary_date']
        ordering = ['-summary_date']
        indexes = [
            models.Index(fields=['company', 'summary_date']),
        ]

    def __str__(self):
        return f"{self.company.name} - {self.summary_date.strftime('%Y-%m-%d')}"


class EmployeeCategory(models.Model):
    """Employee Category - Full-Time, Part-Time, Contractors"""
    class CategoryType(models.TextChoices):
        FULL_TIME = 'full_time', 'Full-Time'
        PART_TIME = 'part_time', 'Part-Time'
        CONTRACTOR = 'contractor', 'Contractor'
        INTERN = 'intern', 'Intern'
        TEMPORARY = 'temporary', 'Temporary'

    company = models.ForeignKey(Company, on_delete=models.CASCADE, related_name='employee_categories')
    category_type = models.CharField(max_length=20, choices=CategoryType.choices)
    count = models.IntegerField(default=0)
    date = models.DateField()
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        unique_together = ['company', 'category_type', 'date']
        ordering = ['-date', 'category_type']
        indexes = [
            models.Index(fields=['company', 'date']),
        ]

    def __str__(self):
        return f"{self.get_category_type_display()} - {self.count} - {self.date.strftime('%Y-%m-%d')}"


class TenureGroup(models.Model):
    """Tenure Grouping - For Tenure Overview"""
    class TenureType(models.TextChoices):
        LAST_30_DAYS = 'last_30_days', 'Last 30 Days'
        ONE_TO_THREE_YEARS = '1_3_years', '1-3 Years'
        THREE_PLUS_YEARS = '3_plus_years', '3+ Years'
        SIX_MONTHS_TO_ONE_YEAR = '6m_1y', '6 Months to 1 Year'

    company = models.ForeignKey(Company, on_delete=models.CASCADE, related_name='tenure_groups')
    tenure_type = models.CharField(max_length=30, choices=TenureType.choices)
    count = models.IntegerField(default=0)
    date = models.DateField()
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        unique_together = ['company', 'tenure_type', 'date']
        ordering = ['-date', 'tenure_type']
        indexes = [
            models.Index(fields=['company', 'date']),
        ]

    def __str__(self):
        return f"{self.get_tenure_type_display()} - {self.count} - {self.date.strftime('%Y-%m-%d')}"


class DepartmentActivity(models.Model):
    """Department Activity - For Department Activity"""
    company = models.ForeignKey(Company, on_delete=models.CASCADE, related_name='department_activities', verbose_name='شرکت')
    department = models.CharField(max_length=100)  # like Operations, Security, Maintenance
    activity_count = models.IntegerField(default=0)
    activity_date = models.DateField()
    change_vs_yesterday = models.IntegerField(default=0)
    change_percent = models.DecimalField(max_digits=5, decimal_places=2, default=0)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        unique_together = ['company', 'department', 'activity_date']
        ordering = ['-activity_date', 'department']
        indexes = [
            models.Index(fields=['company', 'activity_date']),
            models.Index(fields=['department', 'activity_date']),
        ]

    def __str__(self):
        return f"{self.department} - {self.activity_count} - {self.activity_date.strftime('%Y-%m-%d')}"


class CheckInPattern(models.Model):
    """Check-In Patterns - For Check-In Patterns"""
    company = models.ForeignKey(Company, on_delete=models.CASCADE, related_name='check_in_patterns')
    time_slot = models.CharField(max_length=50)  # like "08:00-08:30"
    check_in_count = models.IntegerField(default=0)
    pattern_date = models.DateField()
    is_peak_time = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        unique_together = ['company', 'time_slot', 'pattern_date']
        ordering = ['pattern_date', 'time_slot']
        indexes = [
            models.Index(fields=['company', 'pattern_date']),
            models.Index(fields=['time_slot', 'pattern_date']),
        ]

    def __str__(self):
        return f"{self.time_slot} - {self.check_in_count} - {self.pattern_date.strftime('%Y-%m-%d')}"


class AbsenceReason(models.Model):
    """Absence Reasons - For Absence Reasons Breakdown"""
    class ReasonType(models.TextChoices):
        SICK_LEAVE = 'sick_leave', 'Sick Leave'
        PAID_LEAVE = 'paid_leave', 'Paid Leave'
        UNPAID_LEAVE = 'unpaid_leave', 'Unpaid Leave'
        REMOTE_DAY = 'remote_day', 'Remote Day'
        NO_SHOW = 'no_show', 'No Show'
        VACATION = 'vacation', 'Vacation'
        PERSONAL = 'personal', 'Personal'
        EMERGENCY = 'emergency', 'Emergency'

    company = models.ForeignKey(Company, on_delete=models.CASCADE, related_name='absence_reasons')
    reason_type = models.CharField(max_length=30, choices=ReasonType.choices)
    count = models.IntegerField(default=0)
    absence_date = models.DateField()
    is_most_common = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        unique_together = ['company', 'reason_type', 'absence_date']
        ordering = ['-absence_date', '-count']
        indexes = [
            models.Index(fields=['company', 'absence_date']),
            models.Index(fields=['reason_type', 'absence_date']),
        ]

    def __str__(self):
        return f"{self.get_reason_type_display()} - {self.count} - {self.absence_date.strftime('%Y-%m-%d')}"


class AbsenceTimeline(models.Model):
    """Absence Timeline - For Absence Timeline"""
    company = models.ForeignKey(Company, on_delete=models.CASCADE, related_name='absence_timelines')
    timeline_date = models.DateField()
    time_slot = models.CharField(max_length=50)  # like "08:00", "10:00"
    absence_count = models.IntegerField(default=0)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        unique_together = ['company', 'timeline_date', 'time_slot']
        ordering = ['timeline_date', 'time_slot']
        indexes = [
            models.Index(fields=['company', 'timeline_date']),
            models.Index(fields=['time_slot', 'timeline_date']),
        ]

    def __str__(self):
        return f"{self.timeline_date.strftime('%Y-%m-%d')} - {self.time_slot} - {self.absence_count}"


class EmployeeDocument(models.Model):
    """Employee Documents - For Employee Documents (Document Type, Description, Issue Date, Expiry Date, Document No, Issued At, Remarks)"""
    class DocumentType(models.TextChoices):
        PASSPORT = 'passport', 'Passport'
        ID_CARD = 'id_card', 'ID Card'
        VISA = 'visa', 'Visa'
        WORK_PERMIT = 'work_permit', 'Work Permit'
        CONTRACT = 'contract', 'Contract'
        CERTIFICATE = 'certificate', 'Certificate'
        DEGREE = 'degree', 'Degree'
        TRAINING = 'training', 'Training'
        OTHER = 'other', 'Other'

    company = models.ForeignKey(Company, on_delete=models.CASCADE, related_name='employee_documents')
    employee = models.ForeignKey(Employee, on_delete=models.CASCADE, related_name='documents')
    document_type = models.CharField(max_length=30, choices=DocumentType.choices)
    title = models.CharField(max_length=200, null=True, blank=True)
    description = models.TextField(null=True, blank=True)
    document_file = models.FileField(upload_to='employees/documents/', null=True, blank=True)
    issue_date = models.DateField(null=True, blank=True)
    expiry_date = models.DateField(null=True, blank=True)
    issue_authority = models.CharField(max_length=200, null=True, blank=True)
    issued_at_country = models.CharField(max_length=100, null=True, blank=True)
    document_number = models.CharField(max_length=100, null=True, blank=True)
    remarks = models.TextField(null=True, blank=True)
    is_verified = models.BooleanField(default=False)
    verified_by = models.ForeignKey('organization.CompanyUser', on_delete=models.SET_NULL, null=True, blank=True, related_name='verified_documents')
    verified_at = models.DateTimeField(null=True, blank=True)
    notes = models.TextField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=['company', 'employee', 'document_type']),
            models.Index(fields=['expiry_date']),
        ]

    def __str__(self):
        return f"{self.employee.full_name} - {self.get_document_type_display()} - {self.title}"


class EmployeeFamily(models.Model):
    """Employee Family - For Employee Family (Relation Type, Desc, Relative Name, Relative Date Of Birth)"""
    class RelationshipType(models.TextChoices):
        SPOUSE = 'spouse', 'Spouse'
        WIFE = 'wife', 'Wife'
        HUSBAND = 'husband', 'Husband'
        CHILD = 'child', 'Child'
        PARENT = 'parent', 'Parent'
        FATHER = 'father', 'Father'
        MOTHER = 'mother', 'Mother'
        SIBLING = 'sibling', 'Sibling'
        BROTHER = 'brother', 'Brother'
        SISTER = 'sister', 'Sister'
        OTHER = 'other', 'Other'

    company = models.ForeignKey(Company, on_delete=models.CASCADE, related_name='employee_families')
    employee = models.ForeignKey(Employee, on_delete=models.CASCADE, related_name='family_members')
    relationship_type = models.CharField(max_length=20, choices=RelationshipType.choices)
    description = models.TextField(null=True, blank=True)
    full_name = models.CharField(max_length=200)
    date_of_birth = models.DateField(null=True, blank=True)
    nationality = models.CharField(max_length=100, null=True, blank=True)
    passport_number = models.CharField(max_length=50, null=True, blank=True)
    visa_number = models.CharField(max_length=50, null=True, blank=True)
    visa_expiry_date = models.DateField(null=True, blank=True)
    phone_number = models.CharField(max_length=20, null=True, blank=True)
    email = models.EmailField(null=True, blank=True)
    address = models.TextField(null=True, blank=True)
    is_dependent = models.BooleanField(default=True)
    notes = models.TextField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['relationship_type', 'full_name']
        indexes = [
            models.Index(fields=['company', 'employee', 'relationship_type']),
        ]

    def __str__(self):
        return f"{self.employee.full_name} - {self.get_relationship_type_display()} - {self.full_name}"


class EmployeeEducation(models.Model):
    """Employee Education - For Employee Education/Training"""
    class EducationType(models.TextChoices):
        DEGREE = 'degree', 'Degree'
        CERTIFICATE = 'certificate', 'Certificate'
        TRAINING = 'training', 'Training'
        WORKSHOP = 'workshop', 'Workshop'
        SEMINAR = 'seminar', 'Seminar'
        OTHER = 'other', 'Other'

    class EducationLevel(models.TextChoices):
        HIGH_SCHOOL = 'high_school', 'High School'
        DIPLOMA = 'diploma', 'Diploma'
        ASSOCIATE = 'associate', 'Associate'
        BACHELOR = 'bachelor', 'Bachelor'
        MASTER = 'master', 'Master'
        PHD = 'phd', 'PhD'
        PROFESSIONAL = 'professional', 'Professional'

    company = models.ForeignKey(Company, on_delete=models.CASCADE, related_name='employee_educations')
    employee = models.ForeignKey(Employee, on_delete=models.CASCADE, related_name='educations')
    education_type = models.CharField(max_length=20, choices=EducationType.choices)
    education_level = models.CharField(max_length=20, choices=EducationLevel.choices, null=True, blank=True)
    description = models.TextField(null=True, blank=True)
    institution_name = models.CharField(max_length=200)
    country = models.CharField(max_length=100, null=True, blank=True)
    field_of_study = models.CharField(max_length=200, null=True, blank=True)
    degree_name = models.CharField(max_length=200, null=True, blank=True)
    start_date = models.DateField(null=True, blank=True)
    end_date = models.DateField(null=True, blank=True)
    completion_date = models.DateField(null=True, blank=True)
    grade = models.CharField(max_length=50, null=True, blank=True)
    gpa = models.DecimalField(max_digits=4, decimal_places=2, null=True, blank=True)
    certificate_file = models.FileField(upload_to='employees/education/', null=True, blank=True)
    remarks = models.TextField(null=True, blank=True)
    is_verified = models.BooleanField(default=False)
    notes = models.TextField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-end_date', '-start_date']
        indexes = [
            models.Index(fields=['company', 'employee', 'education_type']),
        ]

    def __str__(self):
        return f"{self.employee.full_name} - {self.get_education_type_display()} - {self.institution_name}"


class EmployeeExperience(models.Model):
    """Employee Experience - For Employee Experience (Work Experience)"""
    company = models.ForeignKey(Company, on_delete=models.CASCADE, related_name='employee_experiences')
    employee = models.ForeignKey(Employee, on_delete=models.CASCADE, related_name='experiences')
    company_name = models.CharField(max_length=200)
    position = models.CharField(max_length=200)
    place = models.CharField(max_length=200, null=True, blank=True)
    job_description = models.TextField(null=True, blank=True)
    start_date = models.DateField()
    end_date = models.DateField(null=True, blank=True)
    is_current_job = models.BooleanField(default=False)
    location = models.CharField(max_length=200, null=True, blank=True)
    gross_salary = models.DecimalField(max_digits=12, decimal_places=2, null=True, blank=True)
    net_salary = models.DecimalField(max_digits=12, decimal_places=2, null=True, blank=True)
    salary = models.DecimalField(max_digits=12, decimal_places=2, null=True, blank=True)
    duration_months = models.IntegerField(null=True, blank=True)
    remarks = models.TextField(null=True, blank=True)
    reason_for_leaving = models.TextField(null=True, blank=True)
    supervisor_name = models.CharField(max_length=200, null=True, blank=True)
    supervisor_contact = models.CharField(max_length=200, null=True, blank=True)
    reference_letter = models.FileField(upload_to='employees/experience/', null=True, blank=True)
    notes = models.TextField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-start_date']
        indexes = [
            models.Index(fields=['company', 'employee', 'start_date']),
        ]

    def __str__(self):
        return f"{self.employee.full_name} - {self.position} at {self.company_name}"

    @property
    def duration(self):
        """Calculate duration automatically"""
        if self.start_date and self.end_date:
            from dateutil.relativedelta import relativedelta
            delta = relativedelta(self.end_date, self.start_date)
            return f"{delta.years * 12 + delta.months} months"
        elif self.start_date and self.is_current_job:
            from dateutil.relativedelta import relativedelta
            from django.utils import timezone
            delta = relativedelta(timezone.now().date(), self.start_date)
            return f"{delta.years * 12 + delta.months} months (Current)"
        return None


class EmployeeLanguage(models.Model):
    """Employee Languages - For Employee Languages (Languages Known)"""
    class ProficiencyLevel(models.TextChoices):
        BEGINNER = 'beginner', 'Beginner'
        ELEMENTARY = 'elementary', 'Elementary'
        INTERMEDIATE = 'intermediate', 'Intermediate'
        ADVANCED = 'advanced', 'Advanced'
        NATIVE = 'native', 'Native'
        FLUENT = 'fluent', 'Fluent'

    class SkillType(models.TextChoices):
        READING = 'reading', 'Reading'
        WRITING = 'writing', 'Writing'
        SPEAKING = 'speaking', 'Speaking'
        LISTENING = 'listening', 'Listening'

    company = models.ForeignKey(Company, on_delete=models.CASCADE, related_name='employee_languages')
    employee = models.ForeignKey(Employee, on_delete=models.CASCADE, related_name='languages')
    language_name = models.CharField(max_length=100, verbose_name='نام زبان')
    proficiency_level = models.CharField(max_length=20, choices=ProficiencyLevel.choices)
    reading_level = models.CharField(max_length=20, choices=ProficiencyLevel.choices, null=True, blank=True)
    writing_level = models.CharField(max_length=20, choices=ProficiencyLevel.choices, null=True, blank=True)
    speaking_level = models.CharField(max_length=20, choices=ProficiencyLevel.choices, null=True, blank=True)
    listening_level = models.CharField(max_length=20, choices=ProficiencyLevel.choices, null=True, blank=True)
    is_native = models.BooleanField(default=False)
    certificate_name = models.CharField(max_length=200, null=True, blank=True)
    certificate_file = models.FileField(upload_to='employees/languages/', null=True, blank=True)
    certificate_date = models.DateField(null=True, blank=True)
    remarks = models.TextField(null=True, blank=True)
    notes = models.TextField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        unique_together = ['company', 'employee', 'language_name']
        ordering = ['-is_native', 'language_name']
        indexes = [
            models.Index(fields=['company', 'employee', 'language_name']),
            models.Index(fields=['proficiency_level']),
        ]

    def __str__(self):
        return f"{self.employee.full_name} - {self.language_name} ({self.get_proficiency_level_display()})"


class EmployeePhoto(models.Model):
    """Employee Photos - For Employee Photos (Upload Face Sides)"""
    class PhotoType(models.TextChoices):
        PROFILE = 'profile', 'Profile'
        ID_CARD = 'id_card', 'ID Card'
        PASSPORT = 'passport', 'Passport'
        VISA = 'visa', 'Visa'
        OFFICIAL = 'official', 'Official'
        CASUAL = 'casual', 'Casual'
        FACE_FRONT = 'face_front', 'Face Front'
        FACE_LEFT = 'face_left', 'Face Left'
        FACE_RIGHT = 'face_right', 'Face Right'
        FACE_ANGLE = 'face_angle', 'Face Angle'
        OTHER = 'other', 'Other'

    class FaceSide(models.TextChoices):
        FRONT = 'front', 'Front'
        LEFT = 'left', 'Left'
        RIGHT = 'right', 'Right'
        ANGLE_45_LEFT = 'angle_45_left', 'Angle 45 Left'
        ANGLE_45_RIGHT = 'angle_45_right', 'Angle 45 Right'
        UP = 'up', 'Up'
        DOWN = 'down', 'Down'

    company = models.ForeignKey(Company, on_delete=models.CASCADE, related_name='employee_photos')
    employee = models.ForeignKey(Employee, on_delete=models.CASCADE, related_name='photos')
    photo_type = models.CharField(max_length=20, choices=PhotoType.choices, default=PhotoType.PROFILE)
    face_side = models.CharField(max_length=20, choices=FaceSide.choices, null=True, blank=True)
    photo = models.ImageField(upload_to='employees/photos/', help_text='Maximum 2MB')
    thumbnail = models.ImageField(upload_to='employees/photos/thumbnails/', null=True, blank=True)
    file_size = models.IntegerField(null=True, blank=True, help_text='Maximum 2MB')
    is_primary = models.BooleanField(default=False)
    is_approved = models.BooleanField(default=False)
    is_for_face_recognition = models.BooleanField(default=False)
    face_recognition_quality_score = models.DecimalField(max_digits=5, decimal_places=2, null=True, blank=True)
    approved_by = models.ForeignKey('organization.CompanyUser', on_delete=models.SET_NULL, null=True, blank=True, related_name='approved_employee_photos')
    approved_at = models.DateTimeField(null=True, blank=True)
    taken_at = models.DateTimeField(null=True, blank=True)
    camera_id = models.CharField(max_length=100, null=True, blank=True)
    upload_progress = models.IntegerField(default=0, help_text='0-100')
    order_index = models.IntegerField(default=0, help_text='For sorting images')
    notes = models.TextField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['order_index', '-is_primary', '-created_at']
        indexes = [
            models.Index(fields=['company', 'employee', 'photo_type']),
            models.Index(fields=['is_primary', 'is_approved']),
            models.Index(fields=['is_for_face_recognition', 'face_side']),
        ]

    def __str__(self):
        return f"{self.employee.full_name} - {self.get_photo_type_display()}"

    def save(self, *args, **kwargs):
        if self.photo:
            self.file_size = self.photo.size
        super().save(*args, **kwargs)


class EmployeeEmergencyContact(models.Model):
    """Employee Emergency Contacts - For Employee Emergency Contacts (Details Tab)"""
    class RelationshipType(models.TextChoices):
        SPOUSE = 'spouse', 'Spouse'
        PARENT = 'parent', 'Parent'
        SIBLING = 'sibling', 'Sibling'
        CHILD = 'child', 'Child'
        FRIEND = 'friend', 'Friend'
        RELATIVE = 'relative', 'Relative'
        OTHER = 'other', 'Other'

    company = models.ForeignKey(Company, on_delete=models.CASCADE, related_name='employee_emergency_contacts')
    employee = models.ForeignKey(Employee, on_delete=models.CASCADE, related_name='emergency_contacts')
    person_name = models.CharField(max_length=200)
    mobile_number = models.CharField(max_length=20, null=True, blank=True)
    email_id = models.EmailField(null=True, blank=True)
    relationship = models.CharField(max_length=20, choices=RelationshipType.choices, null=True, blank=True)
    phone_number = models.CharField(max_length=20, null=True, blank=True)
    address = models.TextField(null=True, blank=True)
    is_primary = models.BooleanField(default=False)
    notes = models.TextField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-is_primary', 'person_name']
        indexes = [
            models.Index(fields=['company', 'employee', 'is_primary']),
        ]

    def __str__(self):
        return f"{self.employee.full_name} - {self.person_name} ({self.get_relationship_display() if self.relationship else 'N/A'})"


class EmployeeDetails(models.Model):
    """Employee Details - For Employee Details (Details Tab)"""
    class SalaryMethod(models.TextChoices):
        MONTHLY = 'monthly', 'Monthly'
        WEEKLY = 'weekly', 'Weekly'
        DAILY = 'daily', 'Daily'
        HOURLY = 'hourly', 'Hourly'

    class DisbursementMethod(models.TextChoices):
        BANK = 'bank', 'Bank'
        CASH = 'cash', 'Cash'
        CHEQUE = 'cheque', 'Cheque'
        TRANSFER = 'transfer', 'Transfer'

    company = models.ForeignKey(Company, on_delete=models.CASCADE, related_name='employee_details')
    employee = models.OneToOneField(Employee, on_delete=models.CASCADE, related_name='details')
    
    # Local Contact Details
    personal_phone = models.CharField(max_length=20, null=True, blank=True)
    office_phone = models.CharField(max_length=20, null=True, blank=True)
    direct_extension_number = models.CharField(max_length=20, null=True, blank=True)
    residence_phone_number = models.CharField(max_length=20, null=True, blank=True)
    personal_email = models.EmailField(null=True, blank=True)
    office_email = models.EmailField(null=True, blank=True)
    local_address = models.TextField(null=True, blank=True)
    residence_contact_full_name = models.CharField(max_length=200, null=True, blank=True)
    spouse_phone_number = models.CharField(max_length=20, null=True, blank=True)
    
    # Home Country Contact Details
    home_country_phone = models.CharField(max_length=20, null=True, blank=True)
    home_country_mobile = models.CharField(max_length=20, null=True, blank=True)
    home_country_spouse_phone = models.CharField(max_length=20, null=True, blank=True)
    home_country_address = models.TextField(null=True, blank=True)
    
    # Wage Protection System (WPS)
    wps_personal_number = models.CharField(max_length=50, null=True, blank=True)
    
    # Salary Options
    salary_method = models.CharField(max_length=20, choices=SalaryMethod.choices, null=True, blank=True)
    disbursement_method = models.CharField(max_length=20, choices=DisbursementMethod.choices, null=True, blank=True)
    
    # Job Costing
    labor_hourly_cost_rate = models.DecimalField(max_digits=10, decimal_places=2, default=0.00)
    
    # Overtime Percentages
    normal_ot_percentage = models.DecimalField(max_digits=5, decimal_places=2, default=0.00)
    holiday_ot_percentage = models.DecimalField(max_digits=5, decimal_places=2, default=0.00)
    
    # Employee Bank Account Details
    company_bank = models.CharField(max_length=200, null=True, blank=True)
    employee_bank = models.CharField(max_length=200, null=True, blank=True)
    employee_bank_account = models.CharField(max_length=100, null=True, blank=True)
    
    # Options
    stop_salary_processing = models.BooleanField(default=False)
    employee_with_overtime = models.BooleanField(default=False)
    time_attendance_required = models.BooleanField(default=True)
    
    # Integration With Financials
    gl_code = models.CharField(max_length=50, null=True, blank=True)
    
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        indexes = [
            models.Index(fields=['company', 'employee']),
        ]

    def __str__(self):
        return f"Details of {self.employee.full_name}"

