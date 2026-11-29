"""
Test-only settings.

Inherits the normal configuration but swaps MySQL for an isolated in-memory
SQLite database, so the unit test suite runs anywhere (no database server
required and no risk to real data).

Usage:
    python manage.py test --settings=core.settings_test
"""
from core.settings import *  # noqa: F401,F403

DATABASES = {
    "default": {
        "ENGINE": "django.db.backends.sqlite3",
        "NAME": ":memory:",
    }
}

# Faster password hashing during tests.
PASSWORD_HASHERS = ["django.contrib.auth.hashers.MD5PasswordHasher"]
