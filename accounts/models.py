from django.db import models
from jalali_date import datetime2jalali, date2jalali
from django.contrib.auth.models import AbstractUser, Group, Permission
from .validators import international_phone_validator, avatar_validator
from .utils import USER_GENDER_CHOICES, generate_new_verify_code
from main.models import General
from django.contrib.auth.models import UserManager


class CustomUserManager(UserManager):
    def create_superuser(self, phone, password, **extra_fields):
        extra_fields.setdefault('is_staff', True)
        extra_fields.setdefault('is_superuser', True)

        if extra_fields.get('is_staff') is not True:
            raise ValueError('Superuser must have is_staff=True.')
        if extra_fields.get('is_superuser') is not True:
            raise ValueError('Superuser must have is_superuser=True.')

        # به جای استفاده از extra_fields، می‌توانید نام کاربری را به صورت دستی تنظیم کنید
        username = 'admin'
        if 'email' in extra_fields:
            del extra_fields['email']

        user, created = self.get_or_create(phone=phone, defaults=extra_fields, username=username)
        if created:
            user.set_password(password)
            user.save()
        return user


# ----------------------------- User ---------------------------------------
class User(AbstractUser):
    ROLE_CHOICES = [
        ("developer", "Developer"),
        ("product", "Product Manager"),
        ("executive", "Founder / Executive"),
        ("sales_marketing", "Sales / Marketing"),
        ("other", "Other"),
    ]

    date_joined = models.DateTimeField("عضویت", auto_now_add=True, null=True)
    last_update = models.DateTimeField("آخرین بروزرسانی", auto_now=True, null=True)
    last_login = models.DateTimeField("آخرین ورود", null=True, blank=True)
    groups = models.ManyToManyField(Group, related_name='custom_user_set')

    # Set a unique related_name for the user_permissions field
    user_permissions = models.ManyToManyField(
        Permission,
        verbose_name=('user permissions'), \
        blank=True, related_name='custom_user_permission_set', \
        help_text=('Specific permissions for this user.'), related_query_name='user')

    phone = models.CharField("تلفن همراه", null=True, unique=True, max_length=20, \
                             validators=[international_phone_validator])
    phone_dial_code = models.CharField("کد کشور", max_length=8, blank=True, default='')
    phone_national_number = models.CharField("شماره داخلی (بدون کد کشور)", max_length=32, blank=True, default='')
    gender = models.CharField("جنسیت", max_length=1, choices=USER_GENDER_CHOICES, default='m')
    avatar = models.ImageField("عکس پروفایل", null=True, blank=True, validators=[avatar_validator], \
                               upload_to='accounts/avatars/',
                               help_text="ابعاد عکس میبایست 1x1 (مربعی) و حجم آن کمتر از 2 مگابایت باشد.")

    valid_phone = models.BooleanField("تایید تلفن همراه", default=False)
    valid_email = models.BooleanField("تایید ایمیل", default=False)

    is_manager = models.BooleanField("مدیر", default=False, help_text="دسترسی کامل دارد.")
    is_author = models.BooleanField("نویسنده", default=False)

    bio = models.TextField(default='', blank=True, verbose_name='Bio')
    email = models.EmailField("ایمیل", unique=True, null=True)

    username = models.CharField(max_length=255, null=True, blank=True, verbose_name='نام کاربری')
    full_name = models.CharField("نام و نام خانوادگی", max_length=255, blank=True, default='')
    business_email = models.EmailField("ایمیل سازمانی", null=True, blank=True)
    company_name = models.CharField("نام شرکت", max_length=255, blank=True, default='')

    role = models.CharField("نقش", max_length=32, choices=ROLE_CHOICES, blank=True, default='')
    country = models.CharField("کشور", max_length=128, blank=True, default='')

    customer_id = models.FloatField(null=True, blank=True)
    factor_access = models.BooleanField(default=False, verbose_name='دسترسی به فاکتورها')

    REQUIRED_FIELDS = ['email']
    objects = CustomUserManager()

    USERNAME_FIELD = 'phone'

    class Meta:
        verbose_name_plural = '   کاربران'
        verbose_name = 'کاربر'

    def get_date_joined(self):
        return datetime2jalali(self.date_joined).strftime('%H:%M - %Y/%m/%d')

    get_date_joined.short_description = 'عضویت'

    def get_date_joined__date_only(self):
        return datetime2jalali(self.date_joined).strftime('%Y/%m/%d')

    def get_last_update(self):
        return datetime2jalali(self.last_update).strftime('%H:%M - %Y/%m/%d')

    get_last_update.short_description = 'آخرین بروزرسانی'

    def get_last_login(self):
        if self.last_login:
            return datetime2jalali(self.last_login).strftime('%H:%M - %Y/%m/%d')
        return "تاکنون وارد سایت نشده است."

    get_last_login.short_description = 'آخرین ورود'

    def get_gender(self):
        if self.gender == 'm':
            return 'آقای'
        elif self.gender == 'f':
            return 'خانم'
        else:
            return 'سایر'

    def __str__(self):
        if self.get_full_name():
            return self.get_full_name()
        elif self.email:
            return str(self.email)
        elif self.username:
            return self.username
        return 'unknown user'

    def profile_check(self):
        if self.first_name and self.last_name and self.email and self.gender and self.phone:
            return True
        return False

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.__previous_phone = self.phone
        self.__previous_email = self.email

    def save(self, *args, **kwargs):
        if self.__previous_phone != self.phone:
            self.valid_phone = False
        if self.__previous_email != self.email:
            self.valid_email = False
        super(User, self).save()

    def get_valid_phone(self):
        return 'خیر' if self.valid_phone else 'بله'


class VerifyCode(General):
    SUBJECT_CHOICES = [
        ("phone", "تلفن همراه"),
        ("email", "ایمیل"),
    ]
    STATUS_CHOICES = [
        (0, "نامعتبر"),
        (1, "معتبر"),
        (2, "اعمال شده"),
    ]
    subject = models.CharField(max_length=20, choices=SUBJECT_CHOICES, verbose_name="نوع کد تایید")
    code = models.CharField(max_length=10, blank=True, editable=False, unique=True,
                            default=generate_new_verify_code, verbose_name="کد تایید")
    status = models.PositiveSmallIntegerField(default=1, choices=STATUS_CHOICES, verbose_name="وضعیت کد")
    attempts = models.PositiveSmallIntegerField(default=0, verbose_name="تعداد تلاش")
    user = models.ForeignKey(User, on_delete=models.CASCADE, verbose_name="کاربر")

    class Meta:
        verbose_name = 'کد تایید'
        verbose_name_plural = 'کدهای تایید'

    def __str__(self):
        return f"{self.subject} - {self.code}"

    @property
    def get_status(self):
        return dict(self.STATUS_CHOICES)[self.status]

    @property
    def get_subject(self):
        return dict(self.SUBJECT_CHOICES)[self.subject]