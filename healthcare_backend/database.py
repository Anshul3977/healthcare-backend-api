"""Database selection for local SQLite, local Postgres, and hosted Neon.

``DATABASE_URL`` wins when it is set. That is the string Neon and Render use.
Discrete ``DATABASE_*`` variables remain the local Docker Compose Postgres
setup. When neither is configured, Django uses a SQLite file so tests and a
quick local run do not need a database server.
"""

from urllib.parse import urlparse

import dj_database_url


def build_databases(base_dir, getenv):
    url = (getenv('DATABASE_URL', default='') or '').strip()
    if url:
        return {'default': postgres_from_url(url)}

    name = (getenv('DATABASE_NAME', default='') or '').strip()
    if name:
        return {
            'default': {
                'ENGINE': 'django.db.backends.postgresql',
                'NAME': name,
                'USER': getenv('DATABASE_USER', default='') or '',
                'PASSWORD': getenv('DATABASE_PASSWORD', default='') or '',
                'HOST': getenv('DATABASE_HOST', default='localhost') or 'localhost',
                'PORT': getenv('DATABASE_PORT', default='5432') or '5432',
            }
        }

    return {
        'default': {
            'ENGINE': 'django.db.backends.sqlite3',
            'NAME': base_dir / 'db.sqlite3',
        }
    }


def postgres_from_url(url):
    """Parse a Postgres URL, including Neon URLs that require SSL.

    ``dj-database-url`` copies query parameters such as ``sslmode=require``
    into ``OPTIONS``. Neon hosts without that parameter still get
    ``sslmode=require``. Pooled Neon hosts (``-pooler``) must not keep a
    Django connection open across transactions, because PgBouncer is in
    transaction mode.
    """
    parsed = dict(dj_database_url.parse(url, conn_max_age=60, conn_health_checks=True))
    host = (parsed.get('HOST') or '')
    host_lower = host.lower()
    port = parsed.get('PORT') or 5432
    parsed['PORT'] = int(port) if str(port).isdigit() else port

    options = dict(parsed.get('OPTIONS') or {})
    if 'sslmode' not in options and host_lower.endswith('.neon.tech'):
        options['sslmode'] = 'require'
    options.setdefault('connect_timeout', 15)
    parsed['OPTIONS'] = options

    if '-pooler' in host_lower:
        parsed['CONN_MAX_AGE'] = 0
        parsed['CONN_HEALTH_CHECKS'] = False
        parsed['DISABLE_SERVER_SIDE_CURSORS'] = True
    else:
        parsed['CONN_MAX_AGE'] = 60
        parsed['CONN_HEALTH_CHECKS'] = True

    # dj-database-url may leave the scheme-qualified path encoded. The library
    # already unquotes the database name; keep that value.
    if urlparse(url).scheme not in {'postgres', 'postgresql'}:
        raise ValueError('DATABASE_URL must be a postgres or postgresql URL.')
    return parsed
