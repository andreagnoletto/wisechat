"""
Tests for channels app -- Channel CRUD, multi-tenancy, webhooks.
"""

import pytest
from django.urls import reverse

from apps.channels.models import Channel


@pytest.fixture
def channel(account):
    return Channel.objects.create(
        account=account,
        name="Website Widget",
        channel_type=Channel.ChannelType.WEB_WIDGET,
    )


@pytest.fixture
def other_channel(other_account):
    return Channel.objects.create(
        account=other_account,
        name="Other Widget",
        channel_type=Channel.ChannelType.WEB_WIDGET,
    )


# ─── Model tests ────────────────────────────────────────────────────────────


@pytest.mark.django_db
class TestChannelModel:
    def test_create(self, channel):
        assert channel.pk is not None
        assert channel.webhook_token  # auto-generated

    def test_str(self, channel):
        assert "Website Widget" in str(channel)

    def test_auto_webhook_token(self, channel):
        assert len(channel.webhook_token) > 20


# ─── API tests ──────────────────────────────────────────────────────────────


@pytest.mark.django_db
class TestChannelAPI:
    def test_list(self, auth_client, channel):
        url = reverse("channel-list")
        response = auth_client.get(url)
        assert response.status_code == 200
        assert len(response.data["results"]) == 1

    def test_create(self, auth_client):
        url = reverse("channel-list")
        response = auth_client.post(url, {
            "name": "Email Inbox",
            "channel_type": "email",
        })
        assert response.status_code == 201
        assert Channel.objects.filter(name="Email Inbox").exists()

    def test_filter_by_type(self, auth_client, channel):
        url = reverse("channel-list") + "?channel_type=web_widget"
        response = auth_client.get(url)
        assert response.status_code == 200
        assert len(response.data["results"]) == 1

    def test_isolation(self, other_auth_client, channel):
        url = reverse("channel-list")
        response = other_auth_client.get(url)
        assert len(response.data["results"]) == 0

    def test_delete(self, auth_client, channel):
        url = reverse("channel-detail", kwargs={"pk": channel.pk})
        response = auth_client.delete(url)
        assert response.status_code == 204
