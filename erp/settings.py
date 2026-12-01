"""Configuración del ERP.

Por defecto los datos se guardan en MongoDB (variable MONGODB_URI).
Si se define DB_ENGINE=sqlite se usa SQLite, útil solo para pruebas rápidas sin conexión.
"""
import os
from pathlib import Path

from django.contrib.messages import constants as messages

try:
    from dotenv import load_dotenv

    load_dotenv(Path(__file__).resolve().parent.parent / ".env")
except ImportError:  # python-dotenv es opcional
    pass

BASE_DIR = Path(__file__).resolve().parent.parent

SECRET_KEY = os.environ.get("DJANGO_SECRET_KEY", "clave-solo-para-desarrollo")
DEBUG = os.environ.get("DJANGO_DEBUG", "True") == "True"
ALLOWED_HOSTS = ["*"] if DEBUG else os.environ.get("DJANGO_ALLOWED_HOSTS", "").split(",")

USE_SQLITE = os.environ.get("DB_ENGINE") == "sqlite"

INSTALLED_APPS = [
    "django.contrib.messages",
    "django.contrib.staticfiles",
    "servicios",
    "inventario",
    "facturacion",
    "gerencia",
]

MIDDLEWARE = [
    "django.middleware.security.SecurityMiddleware",
    "django.middleware.common.CommonMiddleware",
    "django.middleware.csrf.CsrfViewMiddleware",
    "django.contrib.messages.middleware.MessageMiddleware",
    "django.middleware.clickjacking.XFrameOptionsMiddleware",
]

ROOT_URLCONF = "erp.urls"

TEMPLATES = [
    {
        "BACKEND": "django.template.backends.django.DjangoTemplates",
        "DIRS": [BASE_DIR / "templates"],
        "APP_DIRS": True,
        "OPTIONS": {
            "context_processors": [
                "django.template.context_processors.request",
                "django.contrib.messages.context_processors.messages",
            ],
        },
    },
]

WSGI_APPLICATION = "erp.wsgi.application"

if USE_SQLITE:
    DATABASES = {"default": {"ENGINE": "django.db.backends.sqlite3", "NAME": BASE_DIR / "db.sqlite3"}}
    DEFAULT_AUTO_FIELD = "django.db.models.BigAutoField"
    # Las migraciones del repositorio son para MongoDB; en SQLite creen las tablas con
    # python manage.py migrate --run-syncdb
    MIGRATION_MODULES = {app: None for app in ("servicios", "inventario", "facturacion", "gerencia")}
else:
    INSTALLED_APPS.insert(0, "django_mongodb_backend")
    DATABASES = {
        "default": {
            "ENGINE": "django_mongodb_backend",
            "HOST": os.environ.get("MONGODB_URI", "mongodb://localhost:27017"),
            "NAME": os.environ.get("MONGODB_DB", "autocore_erp"),
        }
    }
    DEFAULT_AUTO_FIELD = "django_mongodb_backend.fields.ObjectIdAutoField"

# Los mensajes de confirmación y error viajan en una cookie: no hace falta tabla de sesiones.
MESSAGE_STORAGE = "django.contrib.messages.storage.cookie.CookieStorage"
MESSAGE_TAGS = {messages.ERROR: "danger"}

LANGUAGE_CODE = "es-ec"
TIME_ZONE = "America/Guayaquil"
USE_I18N = True
USE_TZ = True

STATIC_URL = "static/"
STATICFILES_DIRS = [BASE_DIR / "static"]
