"""
Agent models -- custom User, teams, roles, availability.
"""

from django.contrib.auth.models import AbstractUser
from django.db import models


class User(AbstractUser):
    """
    Custom user model for agents / operators.
    Extends AbstractUser with avatar, phone and availability.
    """

    class Availability(models.TextChoices):
        ONLINE = "online", "Online"
        OFFLINE = "offline", "Offline"
        BUSY = "busy", "Busy"

    avatar = models.ImageField(upload_to="avatars/", blank=True, default="")
    phone = models.CharField(max_length=30, blank=True, default="")
    display_name = models.CharField(max_length=150, blank=True, default="")
    availability = models.CharField(
        max_length=10,
        choices=Availability.choices,
        default=Availability.ONLINE,
    )

    class Meta:
        ordering = ["first_name", "last_name"]

    def __str__(self):
        return self.display_name or self.get_full_name() or self.username


class Team(models.Model):
    """
    A group of agents -- e.g. "Sales", "Support L2".
    Scoped to an account.
    """

    account = models.ForeignKey(
        "accounts.Account",
        on_delete=models.CASCADE,
        related_name="teams",
    )
    name = models.CharField(max_length=255)
    description = models.TextField(blank=True, default="")
    is_active = models.BooleanField(default=True)
    members = models.ManyToManyField(
        User,
        through="TeamMember",
        related_name="teams",
    )

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["name"]

    def __str__(self):
        return self.name


class TeamMember(models.Model):
    """
    Pivot table connecting User ↔ Team.
    """

    team = models.ForeignKey(Team, on_delete=models.CASCADE, related_name="team_members")
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name="team_memberships")
    joined_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = ["team", "user"]

    def __str__(self):
        return f"{self.user} in {self.team}"
