"""
URL configuration for Chatwoot OSS.
"""

from django.contrib import admin
from django.http import JsonResponse
from django.urls import include, path
from drf_spectacular.views import SpectacularAPIView, SpectacularSwaggerView


def health_check(request):
    return JsonResponse({"status": "ok"})


urlpatterns = [
    # ── Health Check ────────────────────────────────────────────────────────
    path("health/", health_check, name="health-check"),
    # ── Django Admin ────────────────────────────────────────────────────────
    path("django-admin/", admin.site.urls),
    # ── OpenAPI Schema ──────────────────────────────────────────────────────
    path("api/schema/", SpectacularAPIView.as_view(), name="schema"),
    path(
        "api/schema/swagger-ui/",
        SpectacularSwaggerView.as_view(url_name="schema"),
        name="swagger-ui",
    ),
    # ── API v1 ──────────────────────────────────────────────────────────────
    path("api/v1/auth/", include("apps.agents.urls_auth")),
    path("api/v1/", include("apps.accounts.urls")),
    path("api/v1/", include("apps.agents.urls")),
    path("api/v1/", include("apps.contacts.urls")),
    path("api/v1/", include("apps.conversations.urls")),
    path("api/v1/", include("apps.channels.urls")),
    path("api/v1/", include("apps.automation.urls")),
    path("api/v1/", include("apps.reports.urls")),
    path("api/v1/", include("apps.ai.urls")),
]
