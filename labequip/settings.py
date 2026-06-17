"""
Настройки Django для проекта labequip.

Информационная система «Учёт оборудования лаборатории».
Django 5.x, база данных — SQLite, фронтенд — HTML/CSS без JavaScript.
"""

from pathlib import Path

# Базовый каталог проекта (где лежит manage.py).
BASE_DIR = Path(__file__).resolve().parent.parent

# ВНИМАНИЕ: для учебного проекта ключ хранится прямо здесь.
# В реальном проекте его нужно держать в секрете.
SECRET_KEY = "django-insecure-uchebnyy-kluch-zameni-v-produkcii-1234567890"

# Режим отладки удобен для разработки и показа преподавателю.
DEBUG = True

ALLOWED_HOSTS = ["*"]

# Приложения проекта.
INSTALLED_APPS = [
    "django.contrib.admin",
    "django.contrib.auth",
    "django.contrib.contenttypes",
    "django.contrib.sessions",
    "django.contrib.messages",
    "django.contrib.staticfiles",
    # Приложение учёта оборудования.
    "equipment.apps.EquipmentConfig",
]

MIDDLEWARE = [
    "django.middleware.security.SecurityMiddleware",
    "django.contrib.sessions.middleware.SessionMiddleware",
    "django.middleware.common.CommonMiddleware",
    "django.middleware.csrf.CsrfViewMiddleware",
    "django.contrib.auth.middleware.AuthenticationMiddleware",
    "django.contrib.messages.middleware.MessageMiddleware",
    "django.middleware.clickjacking.XFrameOptionsMiddleware",
]

ROOT_URLCONF = "labequip.urls"

TEMPLATES = [
    {
        "BACKEND": "django.template.backends.django.DjangoTemplates",
        # Шаблоны ищутся внутри каждого приложения (APP_DIRS=True).
        "DIRS": [],
        "APP_DIRS": True,
        "OPTIONS": {
            "context_processors": [
                "django.template.context_processors.debug",
                "django.template.context_processors.request",
                "django.contrib.auth.context_processors.auth",
                "django.contrib.messages.context_processors.messages",
            ],
        },
    },
]

WSGI_APPLICATION = "labequip.wsgi.application"

# База данных SQLite (по умолчанию).
DATABASES = {
    "default": {
        "ENGINE": "django.db.backends.sqlite3",
        "NAME": BASE_DIR / "db.sqlite3",
    }
}

# Валидаторы паролей (для административной части).
AUTH_PASSWORD_VALIDATORS = [
    {"NAME": "django.contrib.auth.password_validation.UserAttributeSimilarityValidator"},
    {"NAME": "django.contrib.auth.password_validation.MinimumLengthValidator"},
    {"NAME": "django.contrib.auth.password_validation.CommonPasswordValidator"},
    {"NAME": "django.contrib.auth.password_validation.NumericPasswordValidator"},
]

# Локализация: русский язык и московское время.
LANGUAGE_CODE = "ru-ru"
TIME_ZONE = "Europe/Moscow"
USE_I18N = True
USE_TZ = True

# Статические файлы (CSS).
STATIC_URL = "static/"

# Тип первичного ключа по умолчанию.
DEFAULT_AUTO_FIELD = "django.db.models.BigAutoField"

# Формат ввода дат в формах (поддержка привычного для РФ формата).
DATE_INPUT_FORMATS = ["%Y-%m-%d", "%d.%m.%Y"]
