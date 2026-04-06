"""
Tests for accounts app -- Account, Membership, multi-tenancy isolation.
"""

import pytest
from django.urls import reverse

from apps.accounts.models import Account, AccountMembership


# ─── Model tests ────────────────────────────────────────────────────────────


@pytest.mark.django_db
class TestAccountModel:
    def test_create_account(self, account):
        assert account.pk is not None
        assert account.name == "Test Account"
        assert account.is_active is True

    def test_str(self, account):
        assert str(account) == "Test Account"


@pytest.mark.django_db
class TestAccountMembershipModel:
    def test_membership_created(self, user, account):
        assert AccountMembership.objects.filter(user=user, account=account).exists()

    def test_unique_together(self, user, account):
        with pytest.raises(Exception):
            AccountMembership.objects.create(
                account=account, user=user, role=AccountMembership.Role.AGENT,
            )


# ─── API tests ──────────────────────────────────────────────────────────────


@pytest.mark.django_db
class TestAccountAPI:
    def test_list_accounts_as_admin(self, admin_client):
        url = reverse("account-list")
        response = admin_client.get(url)
        assert response.status_code == 200

    def test_list_accounts_anon(self, api_client):
        url = reverse("account-list")
        response = api_client.get(url)
        assert response.status_code == 401

    def test_non_admin_forbidden(self, auth_client):
        """Regular agents cannot access the accounts endpoint."""
        url = reverse("account-list")
        response = auth_client.get(url)
        assert response.status_code == 403

    def test_superuser_sees_all_accounts(self, admin_client, account, other_account):
        url = reverse("account-list")
        response = admin_client.get(url)
        ids = [r["id"] for r in response.data["results"]]
        assert account.pk in ids
        assert other_account.pk in ids
