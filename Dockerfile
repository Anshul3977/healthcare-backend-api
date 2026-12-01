# syntax=docker/dockerfile:1
# Slim production image for Render (linux/amd64). Dependencies are built as
# wheels so the runtime stage does not need a compiler. psycopg2-binary ships
# its own libpq, so the runtime image does not install database client packages.

FROM python:3.12-slim-bookworm AS builder

ENV PIP_NO_CACHE_DIR=1 \
    PIP_DISABLE_PIP_VERSION_CHECK=1

WORKDIR /app
COPY requirements.txt .
RUN pip wheel --wheel-dir /wheels -r requirements.txt


FROM python:3.12-slim-bookworm AS runtime

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PIP_NO_CACHE_DIR=1 \
    PIP_DISABLE_PIP_VERSION_CHECK=1 \
    LOG_TO_FILE=false

WORKDIR /app

COPY requirements.txt .
COPY --from=builder /wheels /wheels
RUN pip install --no-cache-dir --no-index --find-links=/wheels -r requirements.txt \
    && rm -rf /wheels

COPY . .

# Static files (admin and the DRF browsable API) are collected at build time.
# DEBUG defaults to true here so the insecure build-only SECRET_KEY is allowed;
# Render sets DEBUG=false at runtime. collectstatic does not open a database.
RUN chmod 755 /app/entrypoint.sh \
    && python manage.py collectstatic --noinput \
    && useradd --create-home --uid 1001 --shell /usr/sbin/nologin appuser \
    && chown -R appuser:appuser /app

USER appuser

EXPOSE 8000

ENTRYPOINT ["/app/entrypoint.sh"]
