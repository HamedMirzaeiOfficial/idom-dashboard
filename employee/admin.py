from django.contrib import admin
from .models import (
    Attendance,
    PerformanceMetrics,
    TimeAttendanceSummary,
    EmployeeCategory,
    TenureGroup,
    DepartmentActivity,
    CheckInPattern,
    AbsenceReason,
    AbsenceTimeline,
    EmployeeDocument,
    EmployeeFamily,
    EmployeeEducation,
    EmployeeExperience,
    EmployeeLanguage,
    EmployeePhoto,
    EmployeeEmergencyContact,
    EmployeeDetails,
)

# -----------------------------
# Attendance
# -----------------------------
@admin.register(Attendance)
class AttendanceAdmin(admin.ModelAdmin):
    list_display = (
        'employee', 'company', 'attendance_date',
        'check_in_time', 'check_out_time',
        'status', 'lateness_minutes'
    )
    list_filter = ('status', 'attendance_date', 'company')
    search_fields = ('employee__full_name',)
    date_hierarchy = 'attendance_date'
    raw_id_fields = ('employee', 'company', 'camera')


# -----------------------------
# Performance Metrics
# -----------------------------
@admin.register(PerformanceMetrics)
class PerformanceMetricsAdmin(admin.ModelAdmin):
    list_display = (
        'employee', 'company', 'metric_date',
        'attendance_rate', 'punctuality_score', 'total_overtime'
    )
    list_filter = ('metric_date', 'company')
    search_fields = ('employee__full_name',)
    date_hierarchy = 'metric_date'
    raw_id_fields = ('employee', 'company')


# -----------------------------
# Time Attendance Summary
# -----------------------------
@admin.register(TimeAttendanceSummary)
class TimeAttendanceSummaryAdmin(admin.ModelAdmin):
    list_display = (
        'company', 'summary_date',
        'total_employees', 'present_count',
        'absent_count', 'attendance_rate'
    )
    list_filter = ('summary_date', 'company')
    date_hierarchy = 'summary_date'
    raw_id_fields = ('company',)


# -----------------------------
# Employee Category
# -----------------------------
@admin.register(EmployeeCategory)
class EmployeeCategoryAdmin(admin.ModelAdmin):
    list_display = ('company', 'category_type', 'count', 'date')
    list_filter = ('category_type', 'date', 'company')
    date_hierarchy = 'date'
    raw_id_fields = ('company',)


# -----------------------------
# Tenure Group
# -----------------------------
@admin.register(TenureGroup)
class TenureGroupAdmin(admin.ModelAdmin):
    list_display = ('company', 'tenure_type', 'count', 'date')
    list_filter = ('tenure_type', 'date', 'company')
    date_hierarchy = 'date'
    raw_id_fields = ('company',)


# -----------------------------
# Department Activity
# -----------------------------
@admin.register(DepartmentActivity)
class DepartmentActivityAdmin(admin.ModelAdmin):
    list_display = (
        'department', 'company', 'activity_date',
        'activity_count', 'change_percent'
    )
    list_filter = ('department', 'activity_date', 'company')
    date_hierarchy = 'activity_date'
    raw_id_fields = ('company',)


# -----------------------------
# Check In Pattern
# -----------------------------
@admin.register(CheckInPattern)
class CheckInPatternAdmin(admin.ModelAdmin):
    list_display = (
        'company', 'time_slot',
        'pattern_date', 'check_in_count', 'is_peak_time'
    )
    list_filter = ('is_peak_time', 'pattern_date', 'company')
    date_hierarchy = 'pattern_date'
    raw_id_fields = ('company',)


# -----------------------------
# Absence Reason
# -----------------------------
@admin.register(AbsenceReason)
class AbsenceReasonAdmin(admin.ModelAdmin):
    list_display = (
        'company', 'reason_type',
        'absence_date', 'count', 'is_most_common'
    )
    list_filter = ('reason_type', 'absence_date', 'company')
    date_hierarchy = 'absence_date'
    raw_id_fields = ('company',)


# -----------------------------
# Absence Timeline
# -----------------------------
@admin.register(AbsenceTimeline)
class AbsenceTimelineAdmin(admin.ModelAdmin):
    list_display = (
        'company', 'timeline_date',
        'time_slot', 'absence_count'
    )
    list_filter = ('timeline_date', 'company')
    date_hierarchy = 'timeline_date'
    raw_id_fields = ('company',)


# -----------------------------
# Employee Document
# -----------------------------
@admin.register(EmployeeDocument)
class EmployeeDocumentAdmin(admin.ModelAdmin):
    list_display = (
        'employee', 'company',
        'document_type', 'title',
        'issue_date', 'expiry_date', 'is_verified'
    )
    list_filter = ('document_type', 'is_verified', 'expiry_date', 'company')
    search_fields = ('employee__full_name', 'document_number', 'title')
    raw_id_fields = ('employee', 'company', 'verified_by')


# -----------------------------
# Employee Family
# -----------------------------
@admin.register(EmployeeFamily)
class EmployeeFamilyAdmin(admin.ModelAdmin):
    list_display = (
        'employee', 'company',
        'relationship_type', 'full_name', 'is_dependent'
    )
    list_filter = ('relationship_type', 'is_dependent', 'company')
    search_fields = ('full_name', 'employee__full_name')
    raw_id_fields = ('employee', 'company')


# -----------------------------
# Employee Education
# -----------------------------
@admin.register(EmployeeEducation)
class EmployeeEducationAdmin(admin.ModelAdmin):
    list_display = (
        'employee', 'education_type',
        'education_level', 'institution_name',
        'start_date', 'end_date', 'is_verified'
    )
    list_filter = ('education_type', 'education_level', 'is_verified')
    search_fields = ('employee__full_name', 'institution_name')
    raw_id_fields = ('employee', 'company')


# -----------------------------
# Employee Experience
# -----------------------------
@admin.register(EmployeeExperience)
class EmployeeExperienceAdmin(admin.ModelAdmin):
    list_display = (
        'employee', 'company_name',
        'position', 'start_date',
        'end_date', 'is_current_job'
    )
    list_filter = ('is_current_job',)
    search_fields = ('employee__full_name', 'company_name', 'position')
    raw_id_fields = ('employee', 'company')


# -----------------------------
# Employee Language
# -----------------------------
@admin.register(EmployeeLanguage)
class EmployeeLanguageAdmin(admin.ModelAdmin):
    list_display = (
        'employee', 'language_name',
        'proficiency_level', 'is_native'
    )
    list_filter = ('proficiency_level', 'is_native')
    search_fields = ('employee__full_name', 'language_name')
    raw_id_fields = ('employee', 'company')


# -----------------------------
# Employee Photo
# -----------------------------
@admin.register(EmployeePhoto)
class EmployeePhotoAdmin(admin.ModelAdmin):
    list_display = (
        'employee', 'photo_type',
        'face_side', 'is_primary',
        'is_approved', 'is_for_face_recognition'
    )
    list_filter = (
        'photo_type', 'face_side',
        'is_primary', 'is_approved',
        'is_for_face_recognition'
    )
    raw_id_fields = ('employee', 'company', 'approved_by')


# -----------------------------
# Employee Emergency Contact
# -----------------------------
@admin.register(EmployeeEmergencyContact)
class EmployeeEmergencyContactAdmin(admin.ModelAdmin):
    list_display = (
        'employee', 'person_name',
        'relationship', 'mobile_number', 'is_primary'
    )
    list_filter = ('relationship', 'is_primary')
    search_fields = ('person_name', 'employee__full_name')
    raw_id_fields = ('employee', 'company')


# -----------------------------
# Employee Details
# -----------------------------
@admin.register(EmployeeDetails)
class EmployeeDetailsAdmin(admin.ModelAdmin):
    list_display = (
        'employee', 'company',
        'salary_method', 'disbursement_method',
        'stop_salary_processing'
    )
    list_filter = (
        'salary_method',
        'disbursement_method',
        'stop_salary_processing'
    )
    raw_id_fields = ('employee', 'company')
