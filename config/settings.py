"""
Django settings for config project (Django 6.0).
https://docs.djangoproject.com/en/6.0/topics/settings/
"""

import os
from pathlib import Path

from django.core.exceptions import ImproperlyConfigured
from dotenv import load_dotenv

BASE_DIR = Path(__file__).resolve().parent.parent
load_dotenv(BASE_DIR / '.env')


def _env_bool(name: str, default: bool) -> bool:
    raw = os.environ.get(name)
    if raw is None or raw.strip() == '':
        return default
    return raw.strip().lower() in ('1', 'true', 'yes', 'on')


DEBUG = _env_bool('DJANGO_DEBUG', True)

# Прод: задайте DJANGO_SECRET_KEY в окружении. При DEBUG=True без ключа подставляется небезопасный ключ только для локалки.
_dev_insecure_key = (
    'django-insecure-u7m!)6ka%3w9(yvb_)umn2f*-f4g32=*$s#s_8ho977)wapfhc'
)
SECRET_KEY = (os.environ.get('DJANGO_SECRET_KEY') or '').strip()
if not SECRET_KEY:
    if DEBUG:
        SECRET_KEY = _dev_insecure_key
    else:
        raise ImproperlyConfigured(
            'Задайте переменную окружения DJANGO_SECRET_KEY при DEBUG=False.',
        )

# Доступ по LAN / домену: список хостов через запятую в DJANGO_ALLOWED_HOSTS.
# Пример (PowerShell): $env:DJANGO_ALLOWED_HOSTS="192.168.0.8" → http://192.168.0.8:8000/
# За HTTPS-прокси при POST без CSRF_TRUSTED_ORIGINS возможен 403 — задайте DJANGO_CSRF_TRUSTED_ORIGINS
# (полный URL со схемой или только хост; для хоста без схемы подставится https://).
_default_allowed_hosts = ['localhost', '127.0.0.1', '[::1]']
_extra_allowed = [
    h.strip()
    for h in os.environ.get('DJANGO_ALLOWED_HOSTS', '').split(',')
    if h.strip()
]
ALLOWED_HOSTS = list(dict.fromkeys(_default_allowed_hosts + _extra_allowed))


def _normalize_csrf_origin(raw: str) -> str:
    o = raw.strip()
    if not o:
        return ''
    if o.startswith('http://') or o.startswith('https://'):
        return o
    return f'https://{o}'


_csrf_raw = [
    o.strip()
    for o in os.environ.get('DJANGO_CSRF_TRUSTED_ORIGINS', '').split(',')
    if o.strip()
]
CSRF_TRUSTED_ORIGINS = list(
    dict.fromkeys(x for x in (_normalize_csrf_origin(o) for o in _csrf_raw) if x)
)


INSTALLED_APPS = [
    'django.contrib.admin',
    'django.contrib.auth',
    'django.contrib.contenttypes',
    'django.contrib.sessions',
    'django.contrib.messages',
    'django.contrib.staticfiles',
    'clinic',
]

MIDDLEWARE = [
    'django.middleware.security.SecurityMiddleware',
    'django.contrib.sessions.middleware.SessionMiddleware',
    'django.middleware.common.CommonMiddleware',
    'django.middleware.csrf.CsrfViewMiddleware',
    'django.contrib.auth.middleware.AuthenticationMiddleware',
    'django.contrib.messages.middleware.MessageMiddleware',
    'django.middleware.clickjacking.XFrameOptionsMiddleware',
]

ROOT_URLCONF = 'config.urls'

TEMPLATES = [
    {
        'BACKEND': 'django.template.backends.django.DjangoTemplates',
        'DIRS': [BASE_DIR / 'templates'],
        'APP_DIRS': True,
        'OPTIONS': {
            'context_processors': [
                'django.template.context_processors.request',
                'django.contrib.auth.context_processors.auth',
                'django.contrib.messages.context_processors.messages',
                'clinic.context_processors.clinic_nav',
            ],
        },
    },
]

WSGI_APPLICATION = 'config.wsgi.application'

DATABASES = {
    'default': {
        'ENGINE': 'django.db.backends.sqlite3',
        'NAME': BASE_DIR / 'db.sqlite3',
    }
}

AUTH_PASSWORD_VALIDATORS = [
    {
        'NAME': 'django.contrib.auth.password_validation.UserAttributeSimilarityValidator',
    },
    {
        'NAME': 'django.contrib.auth.password_validation.MinimumLengthValidator',
    },
    {
        'NAME': 'django.contrib.auth.password_validation.CommonPasswordValidator',
    },
    {
        'NAME': 'django.contrib.auth.password_validation.NumericPasswordValidator',
    },
]

LANGUAGE_CODE = 'ru-RU'

TIME_ZONE = 'Europe/Moscow'

USE_I18N = True

USE_TZ = True

USE_THOUSAND_SEPARATOR = True

# Ведущий слэш обязателен: иначе на вложенных URL {% static %} даёт неверный путь.
STATIC_URL = '/static/'
STATICFILES_DIRS = [BASE_DIR / 'static']
# collectstatic (прод, в т.ч. PythonAnywhere): сюда собираются файлы для раздачи веб-сервером.
STATIC_ROOT = BASE_DIR / 'staticfiles'
MEDIA_URL = '/media/'
MEDIA_ROOT = BASE_DIR / 'media'

# Почта: обращения с формы «Контакты» (send_mail). На PythonAnywhere SMTP часто нужен платный тариф —
# тогда смотрите записи в админке (ContactMessage).
_default_from = (os.environ.get('DJANGO_DEFAULT_FROM_EMAIL') or '').strip() or 'webmaster@localhost'
_default_contact_to = (os.environ.get('DJANGO_CONTACT_TO_EMAIL') or '').strip() or _default_from
DEFAULT_FROM_EMAIL = _default_from
CONTACT_TO_EMAIL = _default_contact_to

CLINIC_CONTACT_PHONE = (os.environ.get('CLINIC_CONTACT_PHONE') or '').strip() or '+7 (000) 000-00-00'
CLINIC_CONTACT_ADDRESS = (
    (os.environ.get('CLINIC_CONTACT_ADDRESS') or '').strip() or 'г. Москва, ул. Примерная, д. 1'
)

_email_host = (os.environ.get('EMAIL_HOST') or '').strip()
if _email_host:
    EMAIL_BACKEND = 'django.core.mail.backends.smtp.EmailBackend'
    EMAIL_HOST = _email_host
    EMAIL_PORT = int(os.environ.get('EMAIL_PORT') or '587')
    EMAIL_HOST_USER = (os.environ.get('EMAIL_HOST_USER') or '').strip()
    EMAIL_HOST_PASSWORD = (os.environ.get('EMAIL_HOST_PASSWORD') or '').strip()
    EMAIL_USE_TLS = _env_bool('EMAIL_USE_TLS', True)
elif DEBUG:
    EMAIL_BACKEND = 'django.core.mail.backends.console.EmailBackend'
else:
    EMAIL_BACKEND = 'django.core.mail.backends.dummy.EmailBackend'

