"""
Shared pytest fixtures and factory definitions.
"""

import pytest
from rest_framework.test import APIClient

from apps.accounts.models import Account, AccountMembership
from apps.agents.models import Team, User
from apps.contacts.models import Contact, Label


# ─── Users ──────────────────────────────────────────────────────────────────


@pytest.fixture
def password():
    return "TestPass123!"


@pytest.fixture
def account(db):
    return Account.objects.create(name="Test Account", domain="test.com")


@pytest.fixture
def other_account(db):
    return Account.objects.create(name="Other Account", domain="other.com")


@pytest.fixture
def user(db, account, password):
    u = User.objects.create_user(
        username="agent1",
        email="agent1@test.com",
        password=password,
        first_name="Agent",
        last_name="One",
        display_name="Agent One",
    )
    AccountMembership.objects.create(account=account, user=u, role=AccountMembership.Role.ADMIN)
    return u


@pytest.fixture
def other_user(db, other_account, password):
    u = User.objects.create_user(
        username="agent2",
        email="agent2@test.com",
        password=password,
        first_name="Agent",
        last_name="Two",
    )
    AccountMembership.objects.create(
        account=other_account, user=u, role=AccountMembership.Role.AGENT,
    )
    return u


@pytest.fixture
def superuser(db, account, password):
    u = User.objects.create_superuser(
        username="superadmin",
        email="super@test.com",
        password=password,
    )
    AccountMembership.objects.create(account=account, user=u, role=AccountMembership.Role.OWNER)
    return u


# ─── API Client ─────────────────────────────────────────────────────────────


@pytest.fixture
def api_client():
    return APIClient()


@pytest.fixture
def auth_client(api_client, user, account):
    api_client.force_authenticate(user=user)
    api_client.credentials(HTTP_X_ACCOUNT_ID=str(account.pk))
    return api_client


@pytest.fixture
def other_auth_client(api_client, other_user, other_account):
    client = APIClient()
    client.force_authenticate(user=other_user)
    client.credentials(HTTP_X_ACCOUNT_ID=str(other_account.pk))
    return client


@pytest.fixture
def admin_client(api_client, superuser, account):
    api_client.force_authenticate(user=superuser)
    api_client.credentials(HTTP_X_ACCOUNT_ID=str(account.pk))
    return api_client


# ─── Domain Objects ─────────────────────────────────────────────────────────


@pytest.fixture
def team(account):
    return Team.objects.create(account=account, name="Support Team")


@pytest.fixture
def contact(account):
    return Contact.objects.create(
        account=account,
        name="John Doe",
        email="john@example.com",
        phone="+5511999999999",
    )


@pytest.fixture
def other_contact(other_account):
    return Contact.objects.create(
        account=other_account,
        name="Jane Other",
        email="jane@other.com",
    )


@pytest.fixture
def label(account):
    return Label.objects.create(account=account, title="VIP", color="#FF0000")
