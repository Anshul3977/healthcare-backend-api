import os
from datetime import timedelta
from pathlib import Path

from decouple import config
from django.core.exceptions import ImproperlyConfigured

from healthcare_backend.database import build_databases
from healthcare_backend.env import as_bool, csv_list

BASE_DIR = Path(__file__).resolve().parent.parent

# Render sets RENDER=true. Use it only as a default so local runs stay in
# debug mode unless DEBUG is explicitly false.
_RENDER = as_bool(os.environ.get('RENDER'), default=False)

DEBUG = as_bool(config('DEBUG', default='False' if _RENDER else 'True'))

_INSECURE_SECRET_KEYS = {
    'django-insecure-build-and-local-only',
    'change-me',
}
SECRET_KEY = config('SECRET_KEY', default='django-insecure-build-and-local-only')
if not DEBUG and SECRET_KEY in _INSECURE_SECRET_KEYS:
    raise ImproperlyConfigured(
        'Set a unique SECRET_KEY when DEBUG is false. '
        'Render generates one from render.yaml (generateValue: true).'
    )

_allowed_default = '*' if DEBUG else 'localhost,127.0.0.1'
ALLOWED_HOSTS = csv_list(config('ALLOWED_HOSTS', default=_allowed_default))
_render_host = os.environ.get('RENDER_EXTERNAL_HOSTNAME', '').strip()
if _render_host and _render_host not in ALLOWED_HOSTS and '*' not in ALLOWED_HOSTS:
    ALLOWED_HOSTS.append(_render_host)
if not ALLOWED_HOSTS:
    ALLOWED_HOSTS = ['localhost', '127.0.0.1']

CSRF_TRUSTED_ORIGINS = csv_list(config('CSRF_TRUSTED_ORIGINS', default=''))
_render_origin = os.environ.get('RENDER_EXTERNAL_URL', '').strip().rstrip('/')
if _render_origin and _render_origin not in CSRF_TRUSTED_ORIGINS:
    CSRF_TRUSTED_ORIGINS.append(_render_origin)

INSTALLED_APPS = [
    'django.contrib.admin',
    'django.contrib.auth',
    'django.contrib.contenttypes',
    'django.contrib.sessions',
    'django.contrib.messages',
    'django.contrib.staticfiles',
    'rest_framework',
    'rest_framework_simplejwt',
    'corsheaders',
    'drf_spectacular',
    'core',
]

MIDDLEWARE = [
    'django.middleware.security.SecurityMiddleware',
    'whitenoise.middleware.WhiteNoiseMiddleware',
    'django.contrib.sessions.middleware.SessionMiddleware',
    'corsheaders.middleware.CorsMiddleware',
    'django.middleware.common.CommonMiddleware',
    'django.middleware.csrf.CsrfViewMiddleware',
    'django.contrib.auth.middleware.AuthenticationMiddleware',
    'django.contrib.messages.middleware.MessageMiddleware',
    'django.middleware.clickjacking.XFrameOptionsMiddleware',
]

ROOT_URLCONF = 'healthcare_backend.urls'

TEMPLATES = [
    {
        'BACKEND': 'django.template.backends.django.DjangoTemplates',
        'DIRS': [],
        'APP_DIRS': True,
        'OPTIONS': {
            'context_processors': [
                'django.template.context_processors.debug',
                'django.template.context_processors.request',
                'django.contrib.auth.context_processors.auth',
                'django.contrib.messages.context_processors.messages',
            ],
        },
    },
]

WSGI_APPLICATION = 'healthcare_backend.wsgi.application'

DATABASES = build_databases(BASE_DIR, config)

AUTH_PASSWORD_VALIDATORS = [
    {'NAME': 'django.contrib.auth.password_validation.UserAttributeSimilarityValidator'},
    {'NAME': 'django.contrib.auth.password_validation.MinimumLengthValidator'},
    {'NAME': 'django.contrib.auth.password_validation.CommonPasswordValidator'},
    {'NAME': 'django.contrib.auth.password_validation.NumericPasswordValidator'},
]

LANGUAGE_CODE = 'en-us'
TIME_ZONE = 'UTC'
USE_I18N = True
USE_TZ = True

STATIC_URL = '/static/'
STATIC_ROOT = BASE_DIR / 'staticfiles'
try:
    STATIC_ROOT.mkdir(parents=True, exist_ok=True)
except OSError:
    pass
STORAGES = {
    'default': {
        'BACKEND': 'django.core.files.storage.FileSystemStorage',
    },
    'staticfiles': {
        'BACKEND': 'whitenoise.storage.CompressedManifestStaticFilesStorage',
    },
}
# Let runserver and the test client find app static files without a prior
# collectstatic. Production (DEBUG false) serves only the collected files.
WHITENOISE_USE_FINDERS = DEBUG

DEFAULT_AUTO_FIELD = 'django.db.models.BigAutoField'

# REST Framework Settings
REST_FRAMEWORK = {
    'DEFAULT_AUTHENTICATION_CLASSES': (
        'rest_framework_simplejwt.authentication.JWTAuthentication',
        'rest_framework.authentication.SessionAuthentication',
    ),
    'DEFAULT_PERMISSION_CLASSES': [
        'rest_framework.permissions.IsAuthenticated',
    ],
    'DEFAULT_PAGINATION_CLASS': 'rest_framework.pagination.PageNumberPagination',
    'PAGE_SIZE': 10,
    'DEFAULT_SCHEMA_CLASS': 'drf_spectacular.openapi.AutoSchema',
}

# Swagger / OpenAPI Settings
# Docs stay public in production. Assets are loaded from the CDN, so the HTML
# pages do not depend on DEBUG or on WhiteNoise.
SPECTACULAR_SETTINGS = {
    'TITLE': 'Healthcare API',
    'DESCRIPTION': 'REST API for managing patients, doctors, and patient-doctor assignments.',
    'VERSION': '1.0.0',
    'SERVE_INCLUDE_SCHEMA': False,
    'SERVE_PUBLIC': True,
    'SERVE_PERMISSIONS': ['rest_framework.permissions.AllowAny'],
    'SERVE_AUTHENTICATION': [],
}

# JWT Settings
SIMPLE_JWT = {
    'ACCESS_TOKEN_LIFETIME': timedelta(hours=5),
    'REFRESH_TOKEN_LIFETIME': timedelta(days=1),
    'ROTATE_REFRESH_TOKENS': False,
    'BLACKLIST_AFTER_ROTATION': True,
}

# CORS Settings. Set CORS_ALLOWED_ORIGINS to a comma-separated list to restrict
# browser callers. When it is unset, all origins are allowed (existing behavior).
_cors_origins = csv_list(config('CORS_ALLOWED_ORIGINS', default=''))
if _cors_origins:
    CORS_ALLOWED_ORIGINS = _cors_origins
    CORS_ALLOW_ALL_ORIGINS = False
else:
    CORS_ALLOW_ALL_ORIGINS = as_bool(config('CORS_ALLOW_ALL_ORIGINS', default='True'))

# TLS terminates at Render's edge. The app sees plain HTTP, and the platform
# health check calls /health over HTTP, so that path is exempt from redirect.
# Real client requests carry X-Forwarded-Proto: https.
SECURE_PROXY_SSL_HEADER = ('HTTP_X_FORWARDED_PROTO', 'https')
USE_X_FORWARDED_HOST = _RENDER
SECURE_SSL_REDIRECT = not DEBUG
SECURE_REDIRECT_EXEMPT = [r'^health/?$']
SESSION_COOKIE_SECURE = not DEBUG
CSRF_COOKIE_SECURE = not DEBUG
SECURE_CONTENT_TYPE_NOSNIFF = True
if not DEBUG:
    SECURE_HSTS_SECONDS = 31536000
    SECURE_HSTS_INCLUDE_SUBDOMAINS = True
    SECURE_HSTS_PRELOAD = True

# ── Logging ──────────────────────────────────────────────────────────
# Render captures stdout. File logs are for local development only; the free
# filesystem is ephemeral and is not writable the same way after a spin-down.
LOG_TO_FILE = as_bool(config('LOG_TO_FILE', default='False' if _RENDER else 'True'))
LOG_DIR = os.path.join(BASE_DIR, 'logs')

_log_handlers = {
    'console': {
        'class': 'logging.StreamHandler',
        'formatter': 'simple',
    },
}
_logger_handlers = ['console']
if LOG_TO_FILE:
    try:
        os.makedirs(LOG_DIR, exist_ok=True)
        _log_handlers['file'] = {
            'class': 'logging.handlers.RotatingFileHandler',
            'filename': os.path.join(LOG_DIR, 'django.log'),
            'maxBytes': 5 * 1024 * 1024,   # 5 MB
            'backupCount': 5,
            'formatter': 'verbose',
        }
        _logger_handlers.append('file')
    except OSError:
        pass

LOGGING = {
    'version': 1,
    'disable_existing_loggers': False,
    'formatters': {
        'verbose': {
            'format': '{asctime} [{levelname}] {name} | {message}',
            'style': '{',
        },
        'simple': {
            'format': '{levelname} {message}',
            'style': '{',
        },
    },
    'handlers': _log_handlers,
    'loggers': {
        'django': {
            'handlers': _logger_handlers,
            'level': 'INFO',
        },
        'django.request': {
            'handlers': _logger_handlers,
            'level': 'ERROR',
            'propagate': False,
        },
        'core': {
            'handlers': _logger_handlers,
            'level': 'DEBUG',
            'propagate': False,
        },
        'healthcare.health': {
            'handlers': _logger_handlers,
            'level': 'INFO',
            'propagate': False,
        },
    },
}
