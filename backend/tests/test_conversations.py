"""
Tests for conversations app -- Conversation, Messages, status transitions, multi-tenancy.
"""

import pytest
from django.urls import reverse

from apps.conversations.models import CannedResponse, Conversation, Message


@pytest.fixture
def conversation(account, contact, user):
    return Conversation.objects.create(
        account=account,
        contact=contact,
        assignee=user,
        status=Conversation.Status.OPEN,
    )


@pytest.fixture
def other_conversation(other_account, other_contact):
    return Conversation.objects.create(
        account=other_account,
        contact=other_contact,
        status=Conversation.Status.OPEN,
    )


@pytest.fixture
def message(conversation, user):
    return Message.objects.create(
        conversation=conversation,
        sender=user,
        content="Hello, how can I help?",
        message_type=Message.MessageType.OUTGOING,
    )


@pytest.fixture
def canned_response(account):
    return CannedResponse.objects.create(
        account=account,
        short_code="greeting",
        content="Hello! How can we help you today?",
    )


# ─── Model tests ────────────────────────────────────────────────────────────


@pytest.mark.django_db
class TestConversationModel:
    def test_create(self, conversation):
        assert conversation.pk is not None
        assert conversation.status == "open"

    def test_str(self, conversation):
        assert f"#{conversation.pk}" in str(conversation)


@pytest.mark.django_db
class TestMessageModel:
    def test_create_message(self, message):
        assert message.pk is not None
        assert message.content == "Hello, how can I help?"


# ─── Conversation API tests ─────────────────────────────────────────────────


@pytest.mark.django_db
class TestConversationAPI:
    def test_list(self, auth_client, conversation):
        url = reverse("conversation-list")
        response = auth_client.get(url)
        assert response.status_code == 200
        assert len(response.data["results"]) == 1

    def test_create(self, auth_client, contact):
        url = reverse("conversation-list")
        response = auth_client.post(url, {
            "contact": contact.pk,
            "status": "open",
        })
        assert response.status_code == 201

    def test_retrieve(self, auth_client, conversation):
        url = reverse("conversation-detail", kwargs={"pk": conversation.pk})
        response = auth_client.get(url)
        assert response.status_code == 200

    def test_isolation(self, other_auth_client, conversation):
        url = reverse("conversation-list")
        response = other_auth_client.get(url)
        assert len(response.data["results"]) == 0

    def test_resolve(self, auth_client, conversation):
        url = reverse("conversation-resolve", kwargs={"pk": conversation.pk})
        response = auth_client.post(url)
        assert response.status_code == 200
        conversation.refresh_from_db()
        assert conversation.status == Conversation.Status.RESOLVED
        assert conversation.resolved_at is not None

    def test_reopen(self, auth_client, conversation):
        conversation.status = Conversation.Status.RESOLVED
        conversation.save()

        url = reverse("conversation-reopen", kwargs={"pk": conversation.pk})
        response = auth_client.post(url)
        assert response.status_code == 200
        conversation.refresh_from_db()
        assert conversation.status == Conversation.Status.OPEN

    def test_snooze(self, auth_client, conversation):
        url = reverse("conversation-snooze", kwargs={"pk": conversation.pk})
        response = auth_client.post(url, {"snoozed_until": "2099-12-31T23:59:59Z"})
        assert response.status_code == 200
        conversation.refresh_from_db()
        assert conversation.status == Conversation.Status.SNOOZED

    def test_snooze_missing_date(self, auth_client, conversation):
        url = reverse("conversation-snooze", kwargs={"pk": conversation.pk})
        response = auth_client.post(url, {})
        assert response.status_code == 400

    def test_assign(self, auth_client, conversation, user):
        url = reverse("conversation-assign", kwargs={"pk": conversation.pk})
        response = auth_client.post(url, {"assignee_id": user.pk})
        assert response.status_code == 200


# ─── Messages API tests ─────────────────────────────────────────────────────


@pytest.mark.django_db
class TestMessageAPI:
    def test_list_messages(self, auth_client, conversation, message):
        url = reverse("conversation-messages", kwargs={"pk": conversation.pk})
        response = auth_client.get(url)
        assert response.status_code == 200

    def test_create_message(self, auth_client, conversation):
        url = reverse("conversation-messages", kwargs={"pk": conversation.pk})
        response = auth_client.post(url, {
            "content": "New message",
            "message_type": 1,
        })
        assert response.status_code == 201
        assert Message.objects.filter(conversation=conversation).count() >= 1


# ─── Canned Response API tests ──────────────────────────────────────────────


@pytest.mark.django_db
class TestCannedResponseAPI:
    def test_list(self, auth_client, canned_response):
        url = reverse("cannedresponse-list")
        response = auth_client.get(url)
        assert response.status_code == 200
        assert len(response.data["results"]) == 1

    def test_create(self, auth_client):
        url = reverse("cannedresponse-list")
        response = auth_client.post(url, {
            "short_code": "thanks",
            "content": "Thank you for reaching out!",
        })
        assert response.status_code == 201

    def test_isolation(self, other_auth_client, canned_response):
        url = reverse("cannedresponse-list")
        response = other_auth_client.get(url)
        assert len(response.data["results"]) == 0
