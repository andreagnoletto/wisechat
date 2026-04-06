"""Account models -- workspace/organization with multi-tenancy support."""

from django.conf import settings
from django.db import models


class Account(models.Model):
    """
    Represents a workspace / organization.
    All tenant-scoped models hold an FK back to this model.
    """

    name = models.CharField(max_length=255)
    domain = models.CharField(max_length=255, blank=True, default="")
    locale = models.CharField(max_length=10, default="pt-BR")
    is_active = models.BooleanField(default=True)

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["-created_at"]

    def __str__(self):
        return self.name


class AccountMembership(models.Model):
    """
    Links users to accounts with a role.
    """

    class Role(models.TextChoices):
        OWNER = "owner", "Owner"
        ADMIN = "admin", "Administrator"
        AGENT = "agent", "Agent"

    account = models.ForeignKey(
        Account,
        on_delete=models.CASCADE,
        related_name="memberships",
    )
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="account_memberships",
    )
    role = models.CharField(
        max_length=20,
        choices=Role.choices,
        default=Role.AGENT,
    )

    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = ["account", "user"]
        ordering = ["-created_at"]

    def __str__(self):
        return f"{self.user} -- {self.account} ({self.role})"
