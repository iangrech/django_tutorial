"""
Django settings for the Section 9 DjangoFinSim deployment exercise.

The project is intentionally environment driven: the same code runs against
SQLite for tests/demos and PostgreSQL for the normal local setup.

Quick start (no PostgreSQL needed):
    USE_SQLITE=1 python manage.py migrate
    USE_SQLITE=1 python manage.py seed_demo_data --with-demo-user

See README.md for the exercise checklist. This skeleton deliberately keeps
DEBUG/dev defaults; Section 9 is about replacing them with production values.
"""
from pathlib import Path
import os

from dotenv import load_dotenv

BASE_DIR = Path(__file__).resolve().parent.parent

# Load a local .env file when present. Real environment variables always win,
# which is what production platforms expect.
load_dotenv(BASE_DIR / ".env")


def env_bool(name: str, default: bool = False) -> bool:
    """Read a boolean such as USE_SQLITE=1 or DJANGO_DEBUG=true."""
    value = os.environ.get(name)
    if value is None:
        return default
    return value.strip().lower() in {"1", "true", "yes", "on"}


def env_list(name: str, default: str = "") -> list[str]:
    """Read a comma-separated environment variable into a clean list."""
    raw = os.environ.get(name, default)
    return [item.strip() for item in raw.split(",") if item.strip()]


# ---------------------------------------------------------------------------
# Core settings
# ---------------------------------------------------------------------------
# This is a tutorial development key. Never reuse it in production; Section 9
# shows how to require a real DJANGO_SECRET_KEY when DEBUG is off.
SECRET_KEY = os.environ.get(
    "DJANGO_SECRET_KEY",
    "django-insecure-section7-dev-only-change-me",
)
DEBUG = env_bool("DJANGO_DEBUG", True)
ALLOWED_HOSTS = env_list(
    "DJANGO_ALLOWED_HOSTS", "localhost,127.0.0.1,testserver"
)

INSTALLED_APPS = [
    "django.contrib.admin",
    "django.contrib.auth",
    "django.contrib.contenttypes",
    "django.contrib.sessions",
    "django.contrib.messages",
    "django.contrib.staticfiles",
    # Third party
    "rest_framework",
    "drf_spectacular",
    # Local apps
    "stocks",
    "api",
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

ROOT_URLCONF = "config.urls"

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
            ],
        },
    },
]

WSGI_APPLICATION = "config.wsgi.application"
ASGI_APPLICATION = "config.asgi.application"

# ---------------------------------------------------------------------------
# Database: PostgreSQL by default, SQLite for tests/demos
# ---------------------------------------------------------------------------
USE_SQLITE = env_bool("USE_SQLITE", False)

if USE_SQLITE:
    DATABASES = {
        "default": {
            "ENGINE": "django.db.backends.sqlite3",
            "NAME": BASE_DIR / "db.sqlite3",
        }
    }
else:
    DATABASES = {
        "default": {
            "ENGINE": "django.db.backends.postgresql",
            "NAME": os.environ.get("POSTGRES_DB", "djangofinsim"),
            "USER": os.environ.get("POSTGRES_USER", "djangofinsim"),
            "PASSWORD": os.environ.get("POSTGRES_PASSWORD", "djangofinsim"),
            "HOST": os.environ.get("POSTGRES_HOST", "127.0.0.1"),
            "PORT": os.environ.get("POSTGRES_PORT", "5432"),
            "CONN_MAX_AGE": 60,
        }
    }

AUTH_PASSWORD_VALIDATORS = [
    {
        "NAME": "django.contrib.auth.password_validation.UserAttributeSimilarityValidator"
    },
    {"NAME": "django.contrib.auth.password_validation.MinimumLengthValidator"},
    {"NAME": "django.contrib.auth.password_validation.CommonPasswordValidator"},
    {"NAME": "django.contrib.auth.password_validation.NumericPasswordValidator"},
]

LANGUAGE_CODE = "en-us"
TIME_ZONE = "UTC"
USE_I18N = True
USE_TZ = True

STATIC_URL = "static/"
STATIC_ROOT = BASE_DIR / "staticfiles"
DEFAULT_AUTO_FIELD = "django.db.models.BigAutoField"

# ---------------------------------------------------------------------------
# Authentication routes
# ---------------------------------------------------------------------------
LOGIN_URL = "login"
LOGIN_REDIRECT_URL = "stocks:home"
LOGOUT_REDIRECT_URL = "login"

# ---------------------------------------------------------------------------
# Django REST Framework + OpenAPI schema
# ---------------------------------------------------------------------------
REST_FRAMEWORK = {
    "DEFAULT_PERMISSION_CLASSES": [
        "rest_framework.permissions.IsAuthenticatedOrReadOnly",
    ],
    "DEFAULT_SCHEMA_CLASS": "drf_spectacular.openapi.AutoSchema",
    "DEFAULT_PAGINATION_CLASS": "rest_framework.pagination.PageNumberPagination",
    "PAGE_SIZE": 50,
}

SPECTACULAR_SETTINGS = {
    "TITLE": "DjangoFinSim API",
    "DESCRIPTION": (
        "Read-only API for tickers and price snapshots. "
        "Interactive documentation lives at /api/docs/."
    ),
    "VERSION": "1.0.0",
    "SERVE_INCLUDE_SCHEMA": False,
}

# ---------------------------------------------------------------------------
# Google Maps
# ---------------------------------------------------------------------------
# Put the key in .env (never in source control). Without a key the detail page
# falls back to an OpenStreetMap iframe, so the project still works offline.
GOOGLE_MAPS_API_KEY = os.environ.get("GOOGLE_MAPS_API_KEY", "")


# ---------------------------------------------------------------------------
# TODO (Section 9): production hardening
# ---------------------------------------------------------------------------
# Work through the checklist in deploy/README.md. At minimum:
#   * default DEBUG to False and require DJANGO_SECRET_KEY when it is off;
#   * read ALLOWED_HOSTS and CSRF_TRUSTED_ORIGINS from the environment;
#   * enable secure cookies, HSTS and the HTTPS redirect toggles;
#   * add WhiteNoise middleware/storage (requirements.txt already includes it);
#   * define STATIC_ROOT and run collectstatic;
#   * switch PostgreSQL credentials to environment variables (already partly
#     done above) and configure gunicorn;
#   * add a /healthz/ endpoint that checks the database;
#   * add Dockerfile, docker-compose.prod.yml, deploy/nginx.conf,
#     deploy/djangofinsim.service and .env.production.example.
#
# The current settings are intentionally the Section 8 development defaults so
# the scaffold runs with `USE_SQLITE=1 python manage.py runserver`.
