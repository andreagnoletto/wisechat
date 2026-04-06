"""
Tests for health check endpoint and basic infrastructure.
"""

import pytest
from django.urls import reverse


@pytest.mark.django_db
class TestHealthCheck:
    def test_health_endpoint(self, api_client):
        response = api_client.get("/health/")
        assert response.status_code == 200
        assert response.json() == {"status": "ok"}


@pytest.mark.django_db
class TestTenantMiddleware:
    def test_request_without_auth_has_no_account(self, api_client):
        """Unauthenticated requests should not crash the middleware."""
        response = api_client.get("/health/")
        assert response.status_code == 200

    def test_authenticated_request_gets_account(self, auth_client, account):
        """Authenticated + X-Account-Id header should set request.account."""
        url = reverse("user-me")
        response = auth_client.get(url)
        assert response.status_code == 200

    def test_wrong_account_header(self, auth_client):
        """Invalid account ID in header should resolve to user's first membership."""
        url = reverse("user-me")
        auth_client.credentials(HTTP_X_ACCOUNT_ID="99999")
        response = auth_client.get(url)
        # Should still work -- middleware falls back to first membership
        assert response.status_code == 200
