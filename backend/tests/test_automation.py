"""
Tests for automation app -- AutomationRule CRUD, multi-tenancy.
"""

import pytest
from django.urls import reverse

from apps.automation.models import AutomationRule


@pytest.fixture
def rule(account, user):
    return AutomationRule.objects.create(
        account=account,
        name="Auto-assign new conversations",
        event_type=AutomationRule.EventType.CONVERSATION_CREATED,
        created_by=user,
    )


# ─── Model tests ────────────────────────────────────────────────────────────


@pytest.mark.django_db
class TestAutomationRuleModel:
    def test_create(self, rule):
        assert rule.pk is not None
        assert rule.is_active is True

    def test_str(self, rule):
        assert "Auto-assign" in str(rule)


# ─── API tests ──────────────────────────────────────────────────────────────


@pytest.mark.django_db
class TestAutomationRuleAPI:
    def test_list(self, auth_client, rule):
        url = reverse("automationrule-list")
        response = auth_client.get(url)
        assert response.status_code == 200
        assert len(response.data["results"]) == 1

    def test_create(self, auth_client):
        url = reverse("automationrule-list")
        response = auth_client.post(url, {
            "name": "Greet new conversation",
            "event_type": "message_created",
        })
        assert response.status_code == 201

    def test_isolation(self, other_auth_client, rule):
        url = reverse("automationrule-list")
        response = other_auth_client.get(url)
        assert len(response.data["results"]) == 0

    def test_toggle_active(self, auth_client, rule):
        url = reverse("automationrule-detail", kwargs={"pk": rule.pk})
        response = auth_client.patch(url, {"is_active": False})
        assert response.status_code == 200
        rule.refresh_from_db()
        assert rule.is_active is False
