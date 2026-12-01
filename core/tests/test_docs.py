from django.contrib.staticfiles import finders
from django.test import SimpleTestCase, override_settings


@override_settings(
    DEBUG=False,
    SECURE_SSL_REDIRECT=True,
    SECURE_PROXY_SSL_HEADER=('HTTP_X_FORWARDED_PROTO', 'https'),
    ALLOWED_HOSTS=['.onrender.com', 'testserver', 'localhost'],
)
class ProductionDocsTests(SimpleTestCase):
    def test_openapi_schema_swagger_and_redoc_return_200(self):
        expectations = (
            ('/api/schema/', 'openapi'),
            ('/api/docs/', 'swagger'),
            ('/api/redoc/', 'redoc'),
        )
        for path, needle in expectations:
            response = self.client.get(path, HTTP_X_FORWARDED_PROTO='https')
            body = response.content.decode()
            self.assertEqual(response.status_code, 200, body[:400])
            self.assertIn(needle, body.lower())

    def test_docs_are_public(self):
        response = self.client.get('/api/docs/', HTTP_X_FORWARDED_PROTO='https')
        self.assertEqual(response.status_code, 200)
        self.assertNotIn('Invalid credentials', response.content.decode())


class StaticAssetTests(SimpleTestCase):
    def test_admin_and_browsable_api_static_files_exist(self):
        self.assertIsNotNone(finders.find('admin/css/base.css'))
        self.assertIsNotNone(finders.find('rest_framework/css/bootstrap.min.css'))
