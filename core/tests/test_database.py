from pathlib import Path

from django.test import SimpleTestCase

from healthcare_backend.database import build_databases, postgres_from_url
from healthcare_backend.env import as_bool, csv_list


def _getenv(values):
    def getenv(key, default=None, cast=None):
        value = values[key] if key in values else default
        if cast is not None and value is not None:
            return cast(value)
        return value
    return getenv


class EnvParsingTests(SimpleTestCase):
    def test_as_bool_accepts_false_strings(self):
        for value in ('False', 'false', '0', 'no', 'off', ' NO '):
            self.assertIs(as_bool(value), False)

    def test_as_bool_accepts_true_strings(self):
        for value in ('True', 'true', '1', 'yes', 'on'):
            self.assertIs(as_bool(value), True)

    def test_as_bool_blank_uses_default(self):
        self.assertIs(as_bool('', default=True), True)
        self.assertIs(as_bool(None, default=False), False)

    def test_csv_list(self):
        self.assertEqual(csv_list(' .onrender.com , localhost '), ['.onrender.com', 'localhost'])
        self.assertEqual(csv_list(''), [])


class DatabaseConfigTests(SimpleTestCase):
    def test_sqlite_when_no_database_settings(self):
        databases = build_databases(Path('/tmp/app'), _getenv({}))
        self.assertEqual(databases['default']['ENGINE'], 'django.db.backends.sqlite3')
        self.assertEqual(databases['default']['NAME'], Path('/tmp/app') / 'db.sqlite3')

    def test_blank_url_and_name_still_use_sqlite(self):
        databases = build_databases(
            Path('/tmp/app'),
            _getenv({'DATABASE_URL': '  ', 'DATABASE_NAME': ''}),
        )
        self.assertEqual(databases['default']['ENGINE'], 'django.db.backends.sqlite3')

    def test_discrete_postgres_settings_skip_ssl(self):
        databases = build_databases(
            Path('/tmp/app'),
            _getenv({
                'DATABASE_NAME': 'healthcare_db',
                'DATABASE_USER': 'healthcare_user',
                'DATABASE_PASSWORD': 'healthcare_pass123',
                'DATABASE_HOST': 'localhost',
                'DATABASE_PORT': '5432',
            }),
        )
        db = databases['default']
        self.assertEqual(db['ENGINE'], 'django.db.backends.postgresql')
        self.assertEqual(db['NAME'], 'healthcare_db')
        self.assertEqual(db['USER'], 'healthcare_user')
        self.assertEqual(db['HOST'], 'localhost')
        self.assertEqual(db['PORT'], '5432')
        self.assertNotIn('OPTIONS', db)

    def test_neon_url_requires_ssl_and_unquotes_password(self):
        url = (
            'postgresql://user:p%40ss@ep-abc.ap-southeast-1.aws.neon.tech/'
            'neondb?sslmode=require&channel_binding=require'
        )
        db = postgres_from_url(url)
        self.assertEqual(db['ENGINE'], 'django.db.backends.postgresql')
        self.assertEqual(db['NAME'], 'neondb')
        self.assertEqual(db['USER'], 'user')
        self.assertEqual(db['PASSWORD'], 'p@ss')
        self.assertEqual(db['HOST'], 'ep-abc.ap-southeast-1.aws.neon.tech')
        self.assertEqual(db['PORT'], 5432)
        self.assertEqual(db['OPTIONS']['sslmode'], 'require')
        self.assertEqual(db['OPTIONS']['channel_binding'], 'require')
        self.assertEqual(db['CONN_MAX_AGE'], 60)
        self.assertTrue(db['CONN_HEALTH_CHECKS'])

    def test_neon_host_without_sslmode_still_requires_ssl(self):
        url = 'postgres://user:pass@ep-abc.ap-southeast-1.aws.neon.tech/neondb'
        db = postgres_from_url(url)
        self.assertEqual(db['OPTIONS']['sslmode'], 'require')

    def test_neon_pooler_does_not_hold_connections(self):
        url = (
            'postgresql://user:pass@ep-abc-pooler.ap-southeast-1.aws.neon.tech/'
            'neondb?sslmode=require'
        )
        db = postgres_from_url(url)
        self.assertEqual(db['OPTIONS']['sslmode'], 'require')
        self.assertEqual(db['CONN_MAX_AGE'], 0)
        self.assertFalse(db['CONN_HEALTH_CHECKS'])
        self.assertTrue(db['DISABLE_SERVER_SIDE_CURSORS'])

    def test_local_database_url_does_not_force_ssl(self):
        url = 'postgresql://healthcare_user:healthcare_pass123@localhost:5432/healthcare_db'
        db = postgres_from_url(url)
        self.assertEqual(db['HOST'], 'localhost')
        self.assertEqual(db['PORT'], 5432)
        self.assertNotIn('sslmode', db['OPTIONS'])
        self.assertEqual(db['CONN_MAX_AGE'], 60)

    def test_database_url_overrides_discrete_settings(self):
        url = 'postgresql://user:pass@ep-abc.ap-southeast-1.aws.neon.tech/neondb?sslmode=require'
        databases = build_databases(
            Path('/tmp/app'),
            _getenv({'DATABASE_URL': url, 'DATABASE_NAME': 'ignored'}),
        )
        self.assertEqual(databases['default']['NAME'], 'neondb')
        self.assertEqual(databases['default']['OPTIONS']['sslmode'], 'require')
