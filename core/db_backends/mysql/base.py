"""
Custom MySQL backend: allow MySQL 8.0 as well as 8.4+.

Django 6.x only ships one MySQL backend whose minimum supported server
version is **8.4** (MariaDB 10.11). On MySQL **8.0.x** Django refuses to
connect with::

    django.db.utils.NotSupportedError: MySQL 8.4 or later is required (found 8.0.46).

This backend subclasses the built-in MySQL backend and lowers only the
minimum version check to **8.0**, so the same code runs on both MySQL 8.0
and 8.4+. Everything else (SQL generation, features, type mapping, the
strict ``sql_mode`` we set via ``OPTIONS``) is inherited unchanged, so the
schema and behaviour on 8.4 stay identical.

Set in ``settings.py``::

    DATABASES["default"]["ENGINE"] = "core.db_backends.mysql"
"""
from django.db.backends.mysql import base as mysql_base
from django.db.backends.mysql import features as mysql_features
from django.utils.functional import cached_property


class DatabaseFeatures(mysql_features.DatabaseFeatures):
    """Same features as the built-in MySQL backend, but MySQL 8.0 is allowed."""

    @cached_property
    def minimum_database_version(self):
        if self.connection.mysql_is_mariadb:
            # Keep Django's default for MariaDB.
            return (10, 11)
        # Lowered from Django's default (8, 4) so MySQL 8.0 is accepted too.
        return (8, 0)


class DatabaseWrapper(mysql_base.DatabaseWrapper):
    """MySQL backend that supports MySQL 8.0 and 8.4+."""

    features_class = DatabaseFeatures
