"""
Tests for reports app -- metrics, multi-tenancy.
"""

import pytest
from django.urls import reverse

from apps.reports.models import ReportMetric


@pytest.fixture
def metric(account):
    return ReportMetric.objects.create(
        account=account,
        date="2025-01-15",
        metric_type=ReportMetric.MetricType.CONVERSATIONS_COUNT,
        value=42,
    )


# ─── Model tests ────────────────────────────────────────────────────────────


@pytest.mark.django_db
class TestReportMetricModel:
    def test_create(self, metric):
        assert metric.pk is not None
        assert metric.value == 42


# ─── API tests ──────────────────────────────────────────────────────────────


@pytest.mark.django_db
class TestReportsAPI:
    def test_overview(self, auth_client, metric):
        url = reverse("reports-overview")
        response = auth_client.get(url, {"days": 7})
        assert response.status_code == 200

    def test_time_series(self, auth_client, metric):
        url = reverse("reports-time-series")
        response = auth_client.get(url, {"days": 7})
        assert response.status_code == 200

    def test_agent_metrics(self, auth_client):
        url = reverse("reports-agents")
        response = auth_client.get(url, {"days": 7})
        assert response.status_code == 200
