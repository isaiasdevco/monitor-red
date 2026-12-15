"""Ajustes de Django para la API del monitor de red.

El proyecto se usa en una sola PC (la del usuario), por eso la configuración
es sencilla: SQLite, sin usuarios y solo escuchando en localhost.
"""

import os
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent.parent

SECRET_KEY = os.environ.get(
    "DJANGO_SECRET_KEY", "solo-para-desarrollo-no-usar-en-produccion"
)
DEBUG = os.environ.get("DJANGO_DEBUG", "1") == "1"
ALLOWED_HOSTS = ["localhost", "127.0.0.1"]

INSTALLED_APPS = [
    "django.contrib.contenttypes",
    "django.contrib.staticfiles",
    "rest_framework",
    "monitor_red",
]

MIDDLEWARE = [
    "django.middleware.security.SecurityMiddleware",
    "django.middleware.common.CommonMiddleware",
]

ROOT_URLCONF = "config.urls"
WSGI_APPLICATION = "config.wsgi.application"

# La CLI y la API comparten el mismo archivo. Se puede cambiar con
# la variable MONITOR_RED_DB o con la opción --db de la CLI.
DATABASES = {
    "default": {
        "ENGINE": "django.db.backends.sqlite3",
        "NAME": os.environ.get("MONITOR_RED_DB", BASE_DIR / "monitor_red.db"),
    }
}

LANGUAGE_CODE = "es"
TIME_ZONE = "America/Guayaquil"
USE_I18N = True
# Las horas se guardan como hora local de la PC, igual que antes con SQLAlchemy
USE_TZ = False

# Con MONITOR_RED_DEMO=1 la tabla en vivo usa los datos de ejemplo
DEMO = os.environ.get("MONITOR_RED_DEMO") == "1"

STATIC_URL = "static/"
DEFAULT_AUTO_FIELD = "django.db.models.BigAutoField"

REST_FRAMEWORK = {
    # Sin usuarios: la API solo escucha en localhost
    "DEFAULT_AUTHENTICATION_CLASSES": [],
    "DEFAULT_PERMISSION_CLASSES": ["rest_framework.permissions.AllowAny"],
    "UNAUTHENTICATED_USER": None,
    "DEFAULT_RENDERER_CLASSES": ["rest_framework.renderers.JSONRenderer"],
}
