"""
Tests for contacts app -- Contact CRUD, Labels, multi-tenancy isolation.
"""

import pytest
from django.urls import reverse

from apps.contacts.models import Contact, ContactLabel, ContactNote, Label


# ─── Model tests ────────────────────────────────────────────────────────────


@pytest.mark.django_db
class TestContactModel:
    def test_create_contact(self, contact):
        assert contact.pk is not None
        assert contact.name == "John Doe"

    def test_str(self, contact):
        assert str(contact) == "John Doe"


@pytest.mark.django_db
class TestLabelModel:
    def test_create_label(self, label):
        assert label.pk is not None
        assert label.title == "VIP"


# ─── Contact API tests ──────────────────────────────────────────────────────


@pytest.mark.django_db
class TestContactAPI:
    def test_list_contacts(self, auth_client, contact):
        url = reverse("contact-list")
        response = auth_client.get(url)
        assert response.status_code == 200
        assert len(response.data["results"]) == 1

    def test_create_contact(self, auth_client):
        url = reverse("contact-list")
        response = auth_client.post(url, {
            "name": "New Contact",
            "email": "new@example.com",
        })
        assert response.status_code == 201
        assert Contact.objects.filter(name="New Contact").exists()

    def test_retrieve_contact(self, auth_client, contact):
        url = reverse("contact-detail", kwargs={"pk": contact.pk})
        response = auth_client.get(url)
        assert response.status_code == 200
        assert response.data["name"] == "John Doe"

    def test_update_contact(self, auth_client, contact):
        url = reverse("contact-detail", kwargs={"pk": contact.pk})
        response = auth_client.patch(url, {"phone": "+5511888888888"})
        assert response.status_code == 200
        contact.refresh_from_db()
        assert contact.phone == "+5511888888888"

    def test_delete_contact(self, auth_client, contact):
        url = reverse("contact-detail", kwargs={"pk": contact.pk})
        response = auth_client.delete(url)
        assert response.status_code == 204
        assert not Contact.objects.filter(pk=contact.pk).exists()

    def test_contact_isolation(self, other_auth_client, contact):
        """Other account should not see this account's contacts."""
        url = reverse("contact-list")
        response = other_auth_client.get(url)
        assert len(response.data["results"]) == 0

    def test_contact_isolation_detail(self, other_auth_client, contact):
        """Other account should not access contacts of another account."""
        url = reverse("contact-detail", kwargs={"pk": contact.pk})
        response = other_auth_client.get(url)
        assert response.status_code == 404

    def test_add_note(self, auth_client, contact):
        url = reverse("contact-notes", kwargs={"pk": contact.pk})
        response = auth_client.post(url, {"content": "This is a note"})
        assert response.status_code == 201
        assert ContactNote.objects.filter(contact=contact).exists()

    def test_list_notes(self, auth_client, contact, user):
        ContactNote.objects.create(contact=contact, user=user, content="Note 1")
        url = reverse("contact-notes", kwargs={"pk": contact.pk})
        response = auth_client.get(url)
        assert response.status_code == 200
        assert len(response.data) >= 1

    def test_add_label_to_contact(self, auth_client, contact, label):
        url = reverse("contact-add-label", kwargs={"pk": contact.pk})
        response = auth_client.post(url, {"label_id": label.pk})
        assert response.status_code == 201
        assert ContactLabel.objects.filter(contact=contact, label=label).exists()

    def test_add_duplicate_label(self, auth_client, contact, label):
        ContactLabel.objects.create(contact=contact, label=label)
        url = reverse("contact-add-label", kwargs={"pk": contact.pk})
        response = auth_client.post(url, {"label_id": label.pk})
        assert response.status_code == 409


# ─── Label API tests ────────────────────────────────────────────────────────


@pytest.mark.django_db
class TestLabelAPI:
    def test_list_labels(self, auth_client, label):
        url = reverse("label-list")
        response = auth_client.get(url)
        assert response.status_code == 200
        assert len(response.data["results"]) == 1

    def test_create_label(self, auth_client):
        url = reverse("label-list")
        response = auth_client.post(url, {"title": "Bug", "color": "#FF0000"})
        assert response.status_code == 201
        assert Label.objects.filter(title="Bug").exists()

    def test_label_isolation(self, other_auth_client, label):
        url = reverse("label-list")
        response = other_auth_client.get(url)
        assert len(response.data["results"]) == 0
