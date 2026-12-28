"""Render deployment settings. Use config.settings for local development."""
import os
from urllib.parse import urlsplit

from django.core.exceptions import ImproperlyConfigured

from .settings import *  # noqa: F403,F401


def required_env(name):
    value = os.environ.get(name, "").strip()
    if not value:
        raise ImproperlyConfigured(f"Set {name} in the production environment.")
    return value


DEBUG = False
SECRET_KEY = required_env("DJANGO_SECRET_KEY")
if len(SECRET_KEY) < 50 or len(set(SECRET_KEY)) < 5 or SECRET_KEY.startswith("django-insecure-"):
    raise ImproperlyConfigured("DJANGO_SECRET_KEY must be a strong, randomly generated key.")

ALLOWED_HOSTS = [
    host.strip()
    for host in (os.environ.get("RENDER_EXTERNAL_HOSTNAME", "") + "," +
                 os.environ.get("DJANGO_ALLOWED_HOSTS", "")).split(",")
    if host.strip()
]
if not ALLOWED_HOSTS or any("*" in host or host.startswith(".") or "/" in host or ":" in host for host in ALLOWED_HOSTS):
    raise ImproperlyConfigured("Set DJANGO_ALLOWED_HOSTS to exact production hostnames.")

# Render terminates HTTPS at its ingress. Do not use these settings on localhost.
SECURE_PROXY_SSL_HEADER = ("HTTP_X_FORWARDED_PROTO", "https")
SECURE_SSL_REDIRECT = True
SECURE_REDIRECT_EXEMPT = [r"^healthz/$"]
SESSION_COOKIE_SECURE = True
CSRF_COOKIE_SECURE = True
SECURE_HSTS_SECONDS = 300  # Increase only after HTTPS is verified.
SECURE_HSTS_INCLUDE_SUBDOMAINS = False
SECURE_HSTS_PRELOAD = False

if os.environ.get("LMS_DB_ENGINE") != "postgresql":
    raise ImproperlyConfigured("Production requires PostgreSQL, not an ephemeral SQLite database.")
if os.environ.get("LMS_DB_SSLMODE") != "verify-full":
    raise ImproperlyConfigured("Production requires LMS_DB_SSLMODE=verify-full.")
required_env("PGSSLROOTCERT")

FRONTEND_URL = required_env("FRONTEND_URL").rstrip("/")
frontend = urlsplit(FRONTEND_URL)
if frontend.scheme != "https" or not frontend.hostname or frontend.username or frontend.password or frontend.path or frontend.query or frontend.fragment:
    raise ImproperlyConfigured("FRONTEND_URL must be the HTTPS origin of the deployed frontend.")

# The browser talks to Next.js; its server-side requests use Django's own origin.
# No broad CORS permissions or cross-site session cookie settings are required.
STATIC_URL = "/static/"
STATIC_ROOT = BASE_DIR / "staticfiles"  # noqa: F405
MIDDLEWARE = list(MIDDLEWARE)  # noqa: F405
MIDDLEWARE.insert(1, "whitenoise.middleware.WhiteNoiseMiddleware")

DEFAULT_FROM_EMAIL = required_env("DEFAULT_FROM_EMAIL")
MAILERS = {
    "default": {
        "BACKEND": "accounts.resend_backend.ResendEmailBackend",
        "OPTIONS": {"api_key": required_env("RESEND_API_KEY")},
    }
}
