from unittest.mock import patch

from django.db.utils import OperationalError
from django.test import SimpleTestCase, TestCase, override_settings

from healthcare_backend.health import database_status


class HealthEndpointTests(TestCase):
    def test_health_returns_json_and_database_ok(self):
        response = self.client.get('/health')
        self.assertEqual(response.status_code, 200)
        self.assertIn('application/json', response['Content-Type'])
        self.assertEqual(response.json(), {'status': 'ok', 'database': 'ok'})

    def test_health_slash_also_returns_200(self):
        response = self.client.get('/health/')
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json()['database'], 'ok')

    def test_health_does_not_require_authentication(self):
        response = self.client.get('/health')
        self.assertNotEqual(response.status_code, 401)
        self.assertNotEqual(response.status_code, 403)

    def test_database_outage_stays_http_200(self):
        with patch(
            'healthcare_backend.health.connection.cursor',
            side_effect=OperationalError('database is down'),
        ):
            response = self.client.get('/health')
        self.assertEqual(response.status_code, 200)
        self.assertEqual(
            response.json(),
            {'status': 'degraded', 'database': 'unavailable'},
        )

    @override_settings(SECURE_SSL_REDIRECT=True)
    def test_health_is_not_redirected_to_https(self):
        response = self.client.get('/health')
        self.assertEqual(response.status_code, 200)


_NEON_DATABASES = {
    'default': {
        'ENGINE': 'django.db.backends.postgresql',
        'NAME': 'neondb',
        'USER': 'user',
        'PASSWORD': 'secret',
        'HOST': 'ep-abc.ap-southeast-1.aws.neon.tech',
        'PORT': 5432,
        'OPTIONS': {'sslmode': 'require', 'channel_binding': 'require'},
    }
}


class PostgresHealthPingTests(SimpleTestCase):
    def test_postgres_ping_passes_sslmode_and_short_timeout(self):
        class FakeCursor:
            def __enter__(self):
                return self

            def __exit__(self, exc_type, exc, tb):
                return False

            def execute(self, sql):
                self.sql = sql

            def fetchone(self):
                return (1,)

        class FakeConnection:
            def cursor(self):
                return FakeCursor()

            def close(self):
                self.closed = True

        with patch('healthcare_backend.health.settings.DATABASES', _NEON_DATABASES), \
                patch('psycopg2.connect', return_value=FakeConnection()) as connect:
            self.assertEqual(database_status(), 'ok')
        kwargs = connect.call_args.kwargs
        self.assertEqual(kwargs['sslmode'], 'require')
        self.assertEqual(kwargs['channel_binding'], 'require')
        self.assertEqual(kwargs['connect_timeout'], 3)
        self.assertEqual(kwargs['host'], 'ep-abc.ap-southeast-1.aws.neon.tech')
        self.assertNotIn('password', str(connect.call_args.args))

    def test_postgres_ping_failure_is_unavailable(self):
        with patch('healthcare_backend.health.settings.DATABASES', _NEON_DATABASES), \
                patch('psycopg2.connect', side_effect=OperationalError('timeout')):
            self.assertEqual(database_status(), 'unavailable')
