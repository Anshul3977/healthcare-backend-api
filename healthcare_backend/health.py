"""Unauthenticated liveness endpoint for Render health checks."""

import logging

from django.conf import settings
from django.db import connection
from drf_spectacular.utils import extend_schema
from rest_framework import serializers
from rest_framework.permissions import AllowAny
from rest_framework.renderers import JSONRenderer
from rest_framework.response import Response
from rest_framework.views import APIView

logger = logging.getLogger('healthcare.health')


class HealthResponseSerializer(serializers.Serializer):
    status = serializers.ChoiceField(choices=['ok', 'degraded'])
    database = serializers.ChoiceField(choices=['ok', 'unavailable'])


class HealthView(APIView):
    """Return HTTP 200 JSON, including whether the database answers.

    Render treats any non-2xx response as a failed health check and will not
    send the deploy live. The database field reports connectivity, but a
    database blip (including a Neon compute that is waking from scale-to-zero)
    must not take the process out of rotation by itself. The Postgres ping
    uses its own short timeout so a suspended database cannot hold the worker
    for the full application connect timeout.
    """

    authentication_classes = []
    permission_classes = [AllowAny]
    renderer_classes = [JSONRenderer]

    @extend_schema(responses={200: HealthResponseSerializer})
    def get(self, request):
        database = database_status()
        payload = {
            'status': 'ok' if database == 'ok' else 'degraded',
            'database': database,
        }
        return Response(payload, status=200)


class HealthSlashView(HealthView):
    """Same check at /health/ so clients that append a slash still get JSON.

    Excluded from the OpenAPI schema so it does not collide with /health.
    """

    @extend_schema(exclude=True)
    def get(self, request):
        return super().get(request)


def database_status():
    engine = settings.DATABASES['default']['ENGINE']
    if 'postgresql' in engine:
        return _postgres_status()
    return _django_status()


def _django_status():
    try:
        with connection.cursor() as cursor:
            cursor.execute('SELECT 1')
            cursor.fetchone()
    except Exception as exc:
        connection.close()
        logger.warning('Health check database ping failed: %s', type(exc).__name__)
        return 'unavailable'
    return 'ok'


def _postgres_status():
    import psycopg2

    db = settings.DATABASES['default']
    options = dict(db.get('OPTIONS') or {})
    kwargs = {
        'dbname': db.get('NAME') or '',
        'connect_timeout': 3,
    }
    if db.get('USER'):
        kwargs['user'] = db['USER']
    if db.get('PASSWORD'):
        kwargs['password'] = db['PASSWORD']
    if db.get('HOST'):
        kwargs['host'] = db['HOST']
    if db.get('PORT'):
        kwargs['port'] = db['PORT']
    for key in ('sslmode', 'channel_binding', 'sslrootcert', 'options'):
        if options.get(key):
            kwargs[key] = options[key]
    conn = None
    try:
        conn = psycopg2.connect(**kwargs)
        with conn.cursor() as cursor:
            cursor.execute('SELECT 1')
            cursor.fetchone()
    except Exception as exc:
        logger.warning('Health check database ping failed: %s', type(exc).__name__)
        return 'unavailable'
    finally:
        if conn is not None:
            conn.close()
    return 'ok'
