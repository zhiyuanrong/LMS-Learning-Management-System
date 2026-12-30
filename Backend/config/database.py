"""Environment-based database settings; SQLite remains the local fallback."""
from django.core.exceptions import ImproperlyConfigured


def database_config(base_dir, env):
    engine = env.get("LMS_DB_ENGINE", "sqlite")
    if engine == "sqlite":
        return {
            "ENGINE": "django.db.backends.sqlite3",
            "NAME": env.get("LMS_SQLITE_PATH") or base_dir / "db.sqlite3",
        }

    if engine != "postgresql":
        raise ImproperlyConfigured("LMS_DB_ENGINE must be sqlite or postgresql.")

    required = ("LMS_DB_NAME", "LMS_DB_USER", "LMS_DB_PASSWORD", "LMS_DB_HOST")
    missing = [name for name in required if not env.get(name)]
    if missing:
        raise ImproperlyConfigured("Missing PostgreSQL settings: " + ", ".join(missing))

    port = env.get("LMS_DB_PORT", "5432")
    if not port.isdecimal() or not 1 <= int(port) <= 65535:
        raise ImproperlyConfigured("LMS_DB_PORT must be a valid TCP port.")
    sslmode = env.get("LMS_DB_SSLMODE", "require")
    if sslmode not in ("disable", "allow", "prefer", "require", "verify-ca", "verify-full"):
        raise ImproperlyConfigured("Invalid LMS_DB_SSLMODE.")

    return {
        "ENGINE": "django.db.backends.postgresql",
        "NAME": env["LMS_DB_NAME"],
        "USER": env["LMS_DB_USER"],
        "PASSWORD": env["LMS_DB_PASSWORD"],
        "HOST": env["LMS_DB_HOST"],
        "PORT": port,
        "CONN_MAX_AGE": 60,
        "CONN_HEALTH_CHECKS": True,
        "OPTIONS": {"sslmode": sslmode, "connect_timeout": 5},
    }
