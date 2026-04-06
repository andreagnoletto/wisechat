"""
Tests for agents app -- User CRUD, Teams, Auth endpoints.
"""

import pytest
from django.urls import reverse

from apps.agents.models import Team, TeamMember, User


# ─── Model tests ────────────────────────────────────────────────────────────


@pytest.mark.django_db
class TestUserModel:
    def test_create_user(self, user):
        assert user.pk is not None
        assert user.username == "agent1"
        assert user.availability == User.Availability.ONLINE

    def test_str_display_name(self, user):
        assert str(user) == "Agent One"

    def test_str_falls_back_to_full_name(self, db, password):
        u = User.objects.create_user(
            username="nondisplay",
            password=password,
            first_name="Foo",
            last_name="Bar",
        )
        assert str(u) == "Foo Bar"


@pytest.mark.django_db
class TestTeamModel:
    def test_create_team(self, team, account):
        assert team.pk is not None
        assert team.account == account
        assert team.is_active is True

    def test_add_member(self, team, user):
        tm = TeamMember.objects.create(team=team, user=user)
        assert tm.pk is not None
        assert user in team.members.all()


# ─── Auth API tests ─────────────────────────────────────────────────────────


@pytest.mark.django_db
class TestAuthAPI:
    def test_login_success(self, api_client, user, password):
        url = reverse("token_obtain_pair")
        response = api_client.post(url, {"username": "agent1", "password": password})
        assert response.status_code == 200
        assert "access" in response.data
        assert "refresh" in response.data

    def test_login_bad_password(self, api_client, user):
        url = reverse("token_obtain_pair")
        response = api_client.post(url, {"username": "agent1", "password": "wrong"})
        assert response.status_code == 401

    def test_register(self, api_client):
        url = reverse("register")
        response = api_client.post(url, {
            "username": "newuser",
            "email": "new@test.com",
            "password": "Str0ngP@ss!",
        })
        assert response.status_code == 201
        assert User.objects.filter(username="newuser").exists()
        # Verify account and membership were created
        from apps.accounts.models import AccountMembership
        membership = AccountMembership.objects.filter(user__username="newuser").first()
        assert membership is not None
        assert membership.role == "administrator"
        assert membership.account is not None

    def test_refresh_token(self, api_client, user, password):
        login_url = reverse("token_obtain_pair")
        tokens = api_client.post(login_url, {"username": "agent1", "password": password}).data

        refresh_url = reverse("token_refresh")
        response = api_client.post(refresh_url, {"refresh": tokens["refresh"]})
        assert response.status_code == 200
        assert "access" in response.data


# ─── Agent API tests ────────────────────────────────────────────────────────


@pytest.mark.django_db
class TestAgentAPI:
    def test_me_endpoint(self, auth_client, user):
        url = reverse("user-me")
        response = auth_client.get(url)
        assert response.status_code == 200
        assert response.data["username"] == "agent1"
        assert "account_id" in response.data

    def test_list_agents(self, auth_client):
        url = reverse("user-list")
        response = auth_client.get(url)
        assert response.status_code == 200

    def test_availability_update(self, auth_client, user):
        url = reverse("user-availability", kwargs={"pk": user.pk})
        response = auth_client.patch(url, {"availability": "busy"})
        assert response.status_code == 200
        user.refresh_from_db()
        assert user.availability == "busy"

    def test_availability_invalid(self, auth_client, user):
        url = reverse("user-availability", kwargs={"pk": user.pk})
        response = auth_client.patch(url, {"availability": "invalid"})
        assert response.status_code == 400


# ─── Team API tests ─────────────────────────────────────────────────────────


@pytest.mark.django_db
class TestTeamAPI:
    def test_list_teams(self, auth_client, team):
        url = reverse("team-list")
        response = auth_client.get(url)
        assert response.status_code == 200
        assert len(response.data["results"]) == 1

    def test_create_team(self, auth_client):
        url = reverse("team-list")
        response = auth_client.post(url, {"name": "New Team"})
        assert response.status_code == 201
        assert Team.objects.filter(name="New Team").exists()

    def test_team_isolation(self, other_auth_client, team):
        """Other account should not see this account's teams."""
        url = reverse("team-list")
        response = other_auth_client.get(url)
        assert len(response.data["results"]) == 0

    def test_add_member(self, auth_client, team, user):
        url = reverse("team-add-member", kwargs={"pk": team.pk})
        response = auth_client.post(url, {"user_id": user.pk})
        assert response.status_code == 201
        assert TeamMember.objects.filter(team=team, user=user).exists()
