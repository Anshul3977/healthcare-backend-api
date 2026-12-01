from django.contrib import admin
from django.urls import path, include
from drf_spectacular.views import (
    SpectacularAPIView,
    SpectacularSwaggerView,
    SpectacularRedocView,
)

from healthcare_backend.health import HealthSlashView, HealthView

urlpatterns = [
    # Exact /health (no redirect) is what Render's healthCheckPath calls.
    path('health', HealthView.as_view(), name='health'),
    path('health/', HealthSlashView.as_view(), name='health-slash'),
    path('admin/', admin.site.urls),
    path('api/', include('core.urls')),

    # OpenAPI schema & interactive docs
    path('api/schema/', SpectacularAPIView.as_view(), name='schema'),
    path('api/docs/', SpectacularSwaggerView.as_view(url_name='schema'), name='swagger-ui'),
    path('api/redoc/', SpectacularRedocView.as_view(url_name='schema'), name='redoc'),
]