from django.db import models
from django.contrib.auth import get_user_model
from organization.models import Company

User = get_user_model()



class Reminder(models.Model):
    """یادآوری‌ها برای User Configuration - Reminders Section"""
    company = models.ForeignKey(Company, on_delete=models.CASCADE, related_name='reminders',
                               verbose_name='شرکت')
    user = models.ForeignKey(UserMaster, on_delete=models.CASCADE, null=True, blank=True,
                           related_name='reminders', verbose_name='کاربر',
                           help_text='اگر خالی باشد، یادآوری عمومی است')
    code = models.CharField(max_length=50, verbose_name='Code',
                           help_text='کد یکتا یادآوری')
    description = models.TextField(verbose_name='Description',
                                  help_text='توضیحات یادآوری')
    group_name = models.CharField(max_length=200, null=True, blank=True, verbose_name='Group Name',
                                 help_text='نام گروه')
    order = models.IntegerField(default=0, verbose_name='Order',
                               help_text='ترتیب نمایش')
    right_panel = models.BooleanField(default=False, verbose_name='Right Panel',
                                     help_text='نمایش در پنل راست')
    grouping_field = models.CharField(max_length=200, null=True, blank=True, verbose_name='Grouping Field',
                                     help_text='فیلد گروه‌بندی')
    is_active = models.BooleanField(default=True, verbose_name='فعال')
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='تاریخ ایجاد')
    updated_at = models.DateTimeField(auto_now=True, verbose_name='تاریخ بروزرسانی')

    class Meta:
        verbose_name = "یادآوری"
        verbose_name_plural = "یادآوری‌ها"
        unique_together = ['company', 'code']
        ordering = ['order', 'code']
        indexes = [
            models.Index(fields=['company', 'user', 'is_active']),
            models.Index(fields=['group_name', 'order']),
        ]

    def __str__(self):
        return f"{self.code} - {self.description[:50]}"


class Constant(models.Model):
    """ثابت‌ها برای User Configuration - Constants Section"""
    company = models.ForeignKey(Company, on_delete=models.CASCADE, related_name='constants',
                               verbose_name='شرکت')
    user = models.ForeignKey(UserMaster, on_delete=models.CASCADE, null=True, blank=True,
                            related_name='constants', verbose_name='کاربر',
                            help_text='اگر خالی باشد، ثابت عمومی است')
    name = models.CharField(max_length=200, verbose_name='Name',
                           help_text='نام ثابت')
    value = models.TextField(verbose_name='Value',
                            help_text='مقدار ثابت')
    is_active = models.BooleanField(default=True, verbose_name='فعال')
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='تاریخ ایجاد')
    updated_at = models.DateTimeField(auto_now=True, verbose_name='تاریخ بروزرسانی')

    class Meta:
        verbose_name = "ثابت"
        verbose_name_plural = "ثابت‌ها"
        unique_together = ['company', 'user', 'name']
        ordering = ['name']
        indexes = [
            models.Index(fields=['company', 'user', 'is_active']),
            models.Index(fields=['name']),
        ]

    def __str__(self):
        return f"{self.name} = {self.value[:50]}"


class UserDefinedField(models.Model):
    """فیلدهای تعریف شده توسط کاربر - User Defined Section"""
    company = models.ForeignKey(Company, on_delete=models.CASCADE, related_name='user_defined_fields',
                               verbose_name='شرکت')
    user = models.ForeignKey(UserMaster, on_delete=models.CASCADE, related_name='user_defined_fields',
                            verbose_name='کاربر')
    label_number = models.IntegerField(verbose_name='Label Number',
                                      help_text='شماره برچسب (1-10)')
    label_text = models.CharField(max_length=200, null=True, blank=True, verbose_name='Label Text',
                                 help_text='متن برچسب (مثال: UD Label 1)')
    value = models.TextField(null=True, blank=True, verbose_name='Value',
                            help_text='مقدار فیلد')
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='تاریخ ایجاد')
    updated_at = models.DateTimeField(auto_now=True, verbose_name='تاریخ بروزرسانی')

    class Meta:
        verbose_name = "فیلد تعریف شده توسط کاربر"
        verbose_name_plural = "فیلدهای تعریف شده توسط کاربر"
        unique_together = ['company', 'user', 'label_number']
        ordering = ['label_number']
        indexes = [
            models.Index(fields=['company', 'user', 'label_number']),
        ]

    def __str__(self):
        return f"{self.label_text or f'UD Label {self.label_number}'} - {self.user.full_name}"


class Module(models.Model):
    """ماژول‌های سیستم - Menu Master"""
    company = models.ForeignKey(Company, on_delete=models.CASCADE, related_name='modules',
                               verbose_name='شرکت')
    parent = models.ForeignKey('self', on_delete=models.CASCADE, null=True, blank=True,
                              related_name='children', verbose_name='ماژول والد',
                              help_text='برای ماژول‌های زیرمجموعه')
    name = models.CharField(max_length=200, verbose_name='Module Name',
                           help_text='نام ماژول (مثال: Events, Employees, Cameras)')
    slug = models.SlugField(max_length=200, verbose_name='Slug')
    description = models.TextField(null=True, blank=True, verbose_name='توضیحات')
    icon = models.CharField(max_length=50, null=True, blank=True, verbose_name='آیکون',
                           help_text='آیکون ماژول')
    order = models.IntegerField(default=0, verbose_name='ترتیب')
    is_active = models.BooleanField(default=True, verbose_name='فعال')
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='تاریخ ایجاد')
    updated_at = models.DateTimeField(auto_now=True, verbose_name='تاریخ بروزرسانی')

    class Meta:
        verbose_name = "ماژول"
        verbose_name_plural = "ماژول‌ها"
        unique_together = ['company', 'slug']
        ordering = ['order', 'name']
        indexes = [
            models.Index(fields=['company', 'parent', 'is_active']),
            models.Index(fields=['order']),
        ]

    def __str__(self):
        if self.parent:
            return f"{self.parent.name} > {self.name}"
        return self.name


class RoleModule(models.Model):
    """ارتباط نقش‌ها با ماژول‌ها - Selected Modules برای Role Master"""
    company = models.ForeignKey(Company, on_delete=models.CASCADE, related_name='role_modules',
                               verbose_name='شرکت')
    role = models.ForeignKey(RoleMaster, on_delete=models.CASCADE, related_name='role_modules',
                            verbose_name='نقش')
    module = models.ForeignKey(Module, on_delete=models.CASCADE, related_name='role_modules',
                              verbose_name='ماژول')
    order = models.IntegerField(default=0, verbose_name='ترتیب',
                               help_text='ترتیب نمایش در Selected Modules')
    is_default = models.BooleanField(default=False, verbose_name='پیش‌فرض',
                                    help_text='برای Set Default Modules')
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='تاریخ ایجاد')
    updated_at = models.DateTimeField(auto_now=True, verbose_name='تاریخ بروزرسانی')

    class Meta:
        verbose_name = "ماژول نقش"
        verbose_name_plural = "ماژول‌های نقش"
        unique_together = ['role', 'module']
        ordering = ['order', 'module__name']
        indexes = [
            models.Index(fields=['company', 'role', 'order']),
            models.Index(fields=['module', 'is_default']),
        ]

    def __str__(self):
        return f"{self.role.name} - {self.module.name}"

