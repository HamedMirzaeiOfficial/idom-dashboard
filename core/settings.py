"""
Copyright (c) 2025 - Hamed Mirzaei|HamedMirzaei2001Official@gmail.com
"""

from pathlib import Path, os
import locale



USE_CELERY = os.getenv('USE_CELERY', False)
# Build paths inside the project like this: BASE_DIR / 'subdir'.
BASE_DIR = Path(__file__).resolve().parent.parent

# -------------------sms.ir --------------------

SMSIR_API_KEY = 'EzXkfWzMr60fE5iJpUaE0uVeichUFU0stezNrqcrGo0fsuhEvdjzwYu2J6sePDOh'

# ------------------------- Configs -------------------------
# ------------------------------------------------------------
SECRET_KEY = os.getenv('SECRET_KEY', 'full_amniat')
DEBUG = os.getenv('DEBUG', True)
DB_ENGINE = os.getenv('DB_ENGINE', 'sqlite3')
DEFAULT_AUTO_FIELD = 'django.db.models.BigAutoField'

ALLOWED_HOSTS = ['127.0.0.1', 'localhost', '148.251.79.149']

CSRF_TRUSTED_ORIGINS = []

ROOT_URLCONF = "core.urls"

SITE_ID = 1


# ----------------- Applications -----------------
# ------------------------------------------------
DEFAULT_APPS = [
    "django.contrib.admin",
    "django.contrib.auth",
    "django.contrib.contenttypes",
    "django.contrib.sessions",
    "django.contrib.messages",
    "django.contrib.staticfiles",
    "django.contrib.humanize",
    'django.contrib.sites',
    'django.contrib.sitemaps',
]

LOCAL_APPS = [
    'main',
    'accounts',
    'article',
    'products',
    'orders', 
    'payments', 
    'wishlist',
    'compare', 
    'cart',
    'dashboard',
]

THIRD_PARTY_APPS = [
    'jalali_date',
    'admin_interface',
    'colorfield',
    "django_ckeditor_5",
    "ckeditor_uploader",
    'sms_ir',
    'crispy_forms',
    'widget_tweaks',
    'sorl.thumbnail',
]

INSTALLED_APPS = THIRD_PARTY_APPS + LOCAL_APPS + DEFAULT_APPS


# ----------------- Middlewares ------------------
# ------------------------------------------------
MIDDLEWARE = [
    "django.middleware.security.SecurityMiddleware",
    "django.contrib.sessions.middleware.SessionMiddleware",
    "django.middleware.locale.LocaleMiddleware",
    "django.middleware.common.CommonMiddleware",
    "django.middleware.csrf.CsrfViewMiddleware",
    "django.contrib.auth.middleware.AuthenticationMiddleware",
    "django.contrib.messages.middleware.MessageMiddleware",
    "django.middleware.clickjacking.XFrameOptionsMiddleware",
    # Admin Access
    'accounts.middlewares.AdminUserMiddleWare',
    # /Admin Access
    'main.middleware.FeedGoneMiddleware',
]


# ----------------- Templates -------------------
# -----------------------------------------------
TEMPLATES = [
    {
        "BACKEND": "django.template.backends.django.DjangoTemplates",
        "DIRS": [BASE_DIR / "templates"],
        "APP_DIRS": True,
        "OPTIONS": {
            "context_processors": [
                "django.template.context_processors.debug",
                "django.template.context_processors.request",
                "django.contrib.auth.context_processors.auth",
                "django.contrib.messages.context_processors.messages",
                'cart.context_processor.cart', 
                'products.context_processor.product_category',
                'products.context_processor.product_category_without_parent',
                'products.context_processor.product_category_first',
                'products.context_processor.product_category_last',
                'wishlist.context_processor.wishlist_count',
                'compare.context_processor.compare_list_count',
                'accounts.context_processors.profile_orders_context',
                
            ],
        },
    },
]

WSGI_APPLICATION = "core.wsgi.application"


# ------------------------- DATABASE -------------------------
# ------------------------------------------------------------
DATABASES = {

}

if DEBUG and DB_ENGINE == 'sqlite3':
    DATABASES['default'] = {
                'ENGINE': 'django.db.backends.sqlite3',
                'NAME': os.path.join('db.sqlite3'),
    }
else:
    DATABASES = {
        'default': {
            'ENGINE': 'django.db.backends.postgresql',
            'NAME': os.getenv('DB_NAME', 'postgres'),  # Default to 'postgres' if not found
            'USER': os.getenv('DB_USER', 'root'),     # Default to 'root' if not found
            'PASSWORD': os.getenv('DB_PASSWORD', ''),  # Default password
            'HOST': os.getenv('DB_HOST', 'localhost'),  # Default to 'localhost' if not found
            'PORT': os.getenv('DB_PORT', ''),     # Default to '5432' if not found
        }
    }



# ------------------ Password validation ---------------------
# ------------------------------------------------------------
AUTH_PASSWORD_VALIDATORS = [
    {
        "NAME": "django.contrib.auth.password_validation.UserAttributeSimilarityValidator",
    },
    {
        "NAME": "django.contrib.auth.password_validation.MinimumLengthValidator",
    },
    {
        "NAME": "django.contrib.auth.password_validation.CommonPasswordValidator",
    },
    {
        "NAME": "django.contrib.auth.password_validation.NumericPasswordValidator",
    },
]


# ---------------------- Internationalization ----------------------
# ------------------------------------------------------------------
LANGUAGE_CODE = "en-us"
LANGUAGES = [
    ("en", "English"),
]
TIME_ZONE = "UTC"
USE_I18N = True
USE_TZ = True


# ---------------------- JalaliDateTimeSettings ----------------------
# ------------------------------------------------------------------
# locale.setlocale(locale.LC_ALL, "fa_IR.UTF-8")

# default settings (optional)
JALALI_DATE_DEFAULTS = {
    'Strftime': {
        'date': '%y/%m/%d',
        'datetime': '%H:%M:%S _ %y/%m/%d',
    },
    'Static': {
        'js': [
            # loading datepicker
            'admin/js/django_jalali.min.js',
            # OR
            # 'admin/jquery.ui.datepicker.jalali/scripts/jquery.ui.core.js',
            # 'admin/jquery.ui.datepicker.jalali/scripts/calendar.js',
            # 'admin/jquery.ui.datepicker.jalali/scripts/jquery.ui.datepicker-cc.js',
            # 'admin/jquery.ui.datepicker.jalali/scripts/jquery.ui.datepicker-cc-fa.js',
            # 'admin/js/main.js',
        ],
        'css': {
            'all': [
                'admin/jquery.ui.datepicker.jalali/themes/base/jquery-ui.min.css',
            ]
        }
    },
}
# ------------------------- STATIC -------------------------
# ------------------------------------------------------------
STATIC_URL = '/static/'
# Use BASE_DIR/static for VPS (user has write access to project directory)
# Can be overridden with STATIC_ROOT environment variable if needed
STATIC_ROOT = os.getenv('STATIC_ROOT', os.path.join(BASE_DIR, "static"))
STATICFILES_DIRS = [
    os.path.join(BASE_DIR, "core/static_files"),
]


# ------------------------- MEDIA -------------------------
# ------------------------------------------------------------
MEDIA_URL = '/media/'
MEDIA_ROOT = os.path.join(BASE_DIR, "media")

# ------------------- Other Configs --------------------
# ------------------------------------------------------
from django.contrib.messages import constants as messages

AUTH_USER_MODEL = 'accounts.User'

X_FRAME_OPTIONS = 'same-origin'

MESSAGE_TAGS = {
    messages.DEBUG: 'info',
    messages.INFO: 'info',
    messages.SUCCESS: 'success',
    messages.WARNING: 'warning',
    messages.ERROR: 'danger',
}

# LOGIN_URL = reverse_lazy('accounts:login')
LOGOUT_REDIRECT_URL = '/'

CRISPY_TEMPLATE_PACK = 'bootstrap4'

# ckeditor
CKEDITOR_UPLOAD_PATH = "ckeditor/uploads/"
CKEDITOR_5_CONFIGS = {
    'default': {
        'toolbar': [
            'heading', '|', 'bold', 'italic', 'underline', 'strikethrough', '|', 'link',
            'bulletedList', 'numberedList', 'todoList', '|', 'alignment', 'outdent', 'indent',
            '|', 'fontSize', 'fontFamily', 'fontColor', 'fontBackgroundColor', '|', 'highlight',
            'removeFormat', '|', 'insertTable', 'blockQuote', 'code', 'codeBlock',
            'horizontalLine', 'imageUpload', 'mediaEmbed', '|', 'undo', 'redo'
        ],
        'image': {
            'toolbar': [
                'imageTextAlternative', 'imageStyle:alignLeft', 'imageStyle:alignCenter',
                'imageStyle:alignRight', 'imageStyle:side', 'imageStyle:full'
            ],
        },
        'table': {
            'contentToolbar': ['tableColumn', 'tableRow', 'mergeTableCells']
        },
        'language': 'fa',  # Optional: Set the language to Persian
    },
}

# CKEDITOR_BASEPATH = "/static/ckeditor/ckeditor/"
# /ckeditor

DEFAULT_PAGINATE_NUMBER = 10


# ------------------------- EMAIL -------------------------
# ------------------------------------------------------------
EMAIL_BACKEND = 'django.core.mail.backends.smtp.EmailBackend'
EMAIL_HOST = os.getenv('EMAIL_HOST')
EMAIL_HOST_USER = os.getenv('EMAIL_HOST_USER')
EMAIL_HOST_PASSWORD = os.getenv('EMAIL_HOST_PASSWORD')
EMAIL_PORT = os.getenv('EMAIL_PORT', '')
EMAIL_USE_TLS = os.getenv('EMAIL_USE_TLS')
DEFAULT_FROM_EMAIL = os.getenv('DEFAULT_FROM_EMAIL')



# ------------------------- SMS -------------------------
# ------------------------------------------------------------
SMS_API_KEY = os.getenv('SMS_API_KEY', '')
SMS_API_SECRET_KEY = os.getenv('SMS_API_SECRET_KEY', '')



# ------------------- SECURITY CONFIGS -------------------
# --------------------------------------------------------
if not bool(DEBUG):
    # security.W016
    CSRF_COOKIE_SECURE = True

    # security.W012
    SESSION_COOKIE_SECURE = True


    # security.W004
    SECURE_HSTS_SECONDS = 31536000 # One year in seconds


    # Another security settings
    # SECURE_HSTS_INCLUDE_SUBDOMAINS = True
    # SECURE_HSTS_PRELOAD = True
    # SECURE_CONTENT_TYPE_NOSNIFF = True


KAVENEGAR_API_KEY = os.getenv('KAVENEGAR_API_KEY')


SESSION_ENGINE = 'django.contrib.sessions.backends.db'

CRISPY_TEMPLATE_PACK = 'bootstrap4'

# ----------------------- payment settings -----------------------
MERCHANT_ID = ''


if DB_ENGINE == 'sqlite3' and DEBUG in ['true', 'True']:
    gateway_callback_url = 'http://127.0.0.1:8000/payments/verify/'
else:
    gateway_callback_url = 'https://smart_app.com/payments/verify/'

ZARINPAL = {
    'gateway_request_url': 'https://www.zarinpal.com/pg/services/WebGate/wsdl',
    'gateway_callback_url': gateway_callback_url,
    'merchant_id': MERCHANT_ID
}


CART_SESSION_ID = 'cart'


SESSION_EXPIRE_AT_BROWSER_CLOSE = True
SESSION_SAVE_EVERY_REQUEST = True
SESSION_COOKIE_AGE = 259200  # 30 minutes


APPEND_SLASH = True
