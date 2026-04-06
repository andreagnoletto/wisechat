"""
Contact models -- CRM-style contact management.
Supports pg_trgm + unaccent for fuzzy search.
"""

from django.db import models

from apps.accounts.mixins import AccountMixin


class Contact(AccountMixin):
    """
    A customer / end-user who interacts via channels.
    Scoped to an account.
    """

    name = models.CharField(max_length=255, db_index=True)
    email = models.EmailField(blank=True, default="", db_index=True)
    phone = models.CharField(max_length=30, blank=True, default="", db_index=True)
    avatar = models.ImageField(upload_to="contacts/avatars/", blank=True, default="")

    # External identifiers (channel-specific)
    identifier = models.CharField(max_length=255, blank=True, default="", db_index=True)

    # Additional info stored as JSON
    custom_attributes = models.JSONField(default=dict, blank=True)

    # Location
    city = models.CharField(max_length=100, blank=True, default="")
    country = models.CharField(max_length=100, blank=True, default="")

    last_activity_at = models.DateTimeField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["-last_activity_at", "-created_at"]

    def __str__(self):
        return self.name


class ContactNote(models.Model):
    """
    Internal notes about a contact (visible only to agents).
    """

    contact = models.ForeignKey(
        Contact,
        on_delete=models.CASCADE,
        related_name="notes",
    )
    user = models.ForeignKey(
        "agents.User",
        on_delete=models.SET_NULL,
        null=True,
        related_name="contact_notes",
    )
    content = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at"]

    def __str__(self):
        return f"Note on {self.contact.name} by {self.user}"


class Label(AccountMixin):
    """
    Reusable label / tag for contacts and conversations.
    Scoped to an account.
    """

    title = models.CharField(max_length=100)
    description = models.CharField(max_length=255, blank=True, default="")
    color = models.CharField(max_length=7, default="#1976D2")  # hex color

    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["title"]

    def __str__(self):
        return self.title


class ContactLabel(models.Model):
    """
    Pivot: Contact ↔ Label.
    """

    contact = models.ForeignKey(Contact, on_delete=models.CASCADE, related_name="contact_labels")
    label = models.ForeignKey(Label, on_delete=models.CASCADE, related_name="contact_labels")
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = ["contact", "label"]

    def __str__(self):
        return f"{self.contact.name} -- {self.label.title}"
