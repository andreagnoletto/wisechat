"""
Tests for AI app -- Knowledge articles CRUD, multi-tenancy.
AI service calls are not tested here (require LLM/external APIs).
"""

import pytest
from django.urls import reverse

from apps.ai.models import KnowledgeArticle


@pytest.fixture
def article(account):
    return KnowledgeArticle.objects.create(
        account=account,
        title="How to Reset Password",
        content="Go to settings, click 'Reset Password', follow the instructions.",
        category="self-service",
    )


# ─── Model tests ────────────────────────────────────────────────────────────


@pytest.mark.django_db
class TestKnowledgeArticleModel:
    def test_create(self, article):
        assert article.pk is not None
        assert article.title == "How to Reset Password"


# ─── API tests ──────────────────────────────────────────────────────────────


@pytest.mark.django_db
class TestKnowledgeArticleAPI:
    def test_list(self, auth_client, article):
        url = reverse("knowledge-list")
        response = auth_client.get(url)
        assert response.status_code == 200
        assert len(response.data["results"]) == 1

    def test_create(self, auth_client):
        url = reverse("knowledge-list")
        response = auth_client.post(url, {
            "title": "New Article",
            "content": "Some help content here.",
        })
        assert response.status_code == 201

    def test_update(self, auth_client, article):
        url = reverse("knowledge-detail", kwargs={"pk": article.pk})
        response = auth_client.patch(url, {"title": "Updated Title"})
        assert response.status_code == 200
        article.refresh_from_db()
        assert article.title == "Updated Title"

    def test_delete(self, auth_client, article):
        url = reverse("knowledge-detail", kwargs={"pk": article.pk})
        response = auth_client.delete(url)
        assert response.status_code == 204

    def test_isolation(self, other_auth_client, article):
        url = reverse("knowledge-list")
        response = other_auth_client.get(url)
        assert len(response.data["results"]) == 0
