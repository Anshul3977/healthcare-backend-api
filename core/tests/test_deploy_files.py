from pathlib import Path

from django.test import SimpleTestCase

ROOT = Path(__file__).resolve().parents[2]


class DeployFileTests(SimpleTestCase):
    def test_render_blueprint_is_free_singapore_docker(self):
        text = (ROOT / 'render.yaml').read_text()
        self.assertIn('plan: free', text)
        self.assertIn('region: singapore', text)
        self.assertIn('runtime: docker', text)
        self.assertIn('healthCheckPath: /health', text)
        self.assertIn('key: DATABASE_URL', text)
        self.assertIn('sync: false', text)
        self.assertIn('key: SECRET_KEY', text)
        self.assertIn('generateValue: true', text)
        self.assertIn('key: DEBUG', text)
        self.assertIn('value: "False"', text)
        self.assertIn('key: ALLOWED_HOSTS', text)
        self.assertNotIn('neon.tech', text)
        self.assertNotIn('password:', text.lower())

    def test_dockerfile_collects_static_and_entrypoint_binds_port(self):
        dockerfile = (ROOT / 'Dockerfile').read_text()
        entrypoint = (ROOT / 'entrypoint.sh').read_text()
        self.assertIn('python:3.12-slim-bookworm', dockerfile)
        self.assertIn('collectstatic --noinput', dockerfile)
        self.assertIn('ENTRYPOINT ["/app/entrypoint.sh"]', dockerfile)
        self.assertIn('python manage.py migrate --noinput', entrypoint)
        self.assertIn('--bind "0.0.0.0:${PORT:-8000}"', entrypoint)
        self.assertIn('exec gunicorn healthcare_backend.wsgi:application', entrypoint)
        self.assertIn('DATABASE_URL or DATABASE_NAME is required when DEBUG is false.', entrypoint)

    def test_requirements_include_production_servers(self):
        requirements = (ROOT / 'requirements.txt').read_text()
        self.assertIn('gunicorn==23.0.0', requirements)
        self.assertIn('whitenoise==6.8.2', requirements)
        self.assertIn('dj-database-url==2.3.0', requirements)
