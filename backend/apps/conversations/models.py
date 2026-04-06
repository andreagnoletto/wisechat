"""
Conversation and Message models -- core of the chat system.
"""

from django.conf import settings
from django.db import models


class Conversation(models.Model):
    """
    A conversation thread between a contact and agents.
    Scoped to an account.
    """

    account = models.ForeignKey(
        "accounts.Account",
        on_delete=models.CASCADE,
        related_name="conversations",
    )

    class Status(models.TextChoices):
        OPEN = "open", "Open"
        RESOLVED = "resolved", "Resolved"
        PENDING = "pending", "Pending"
        SNOOZED = "snoozed", "Snoozed"

    class Priority(models.IntegerChoices):
        NONE = 0, "None"
        LOW = 1, "Low"
        MEDIUM = 2, "Medium"
        HIGH = 3, "High"
        URGENT = 4, "Urgent"

    contact = models.ForeignKey(
        "contacts.Contact",
        on_delete=models.CASCADE,
        related_name="conversations",
    )
    assignee = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="assigned_conversations",
    )
    team = models.ForeignKey(
        "agents.Team",
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="conversations",
    )

    status = models.CharField(
        max_length=20,
        choices=Status.choices,
        default=Status.OPEN,
        db_index=True,
    )
    priority = models.IntegerField(
        choices=Priority.choices,
        default=Priority.NONE,
    )

    # Channel info (will be FK to Channel model in Phase 3)
    channel_type = models.CharField(max_length=50, default="web_widget")
    channel = models.ForeignKey(
        "chat_channels.Channel",
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="conversations",
    )

    subject = models.CharField(max_length=500, blank=True, default="")

    # Timestamps
    first_reply_at = models.DateTimeField(null=True, blank=True)
    resolved_at = models.DateTimeField(null=True, blank=True)
    snoozed_until = models.DateTimeField(null=True, blank=True)
    last_activity_at = models.DateTimeField(auto_now=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-last_activity_at"]

    def __str__(self):
        return f"#{self.pk} -- {self.contact.name} ({self.status})"


class Message(models.Model):
    """
    A single message within a conversation.
    """

    class MessageType(models.IntegerChoices):
        INCOMING = 0, "Incoming"
        OUTGOING = 1, "Outgoing"
        ACTIVITY = 2, "Activity"
        TEMPLATE = 3, "Template"

    class ContentType(models.TextChoices):
        TEXT = "text", "Text"
        IMAGE = "image", "Image"
        FILE = "file", "File"
        AUDIO = "audio", "Audio"
        VIDEO = "video", "Video"
        LOCATION = "location", "Location"
        CARDS = "cards", "Cards"

    conversation = models.ForeignKey(
        Conversation,
        on_delete=models.CASCADE,
        related_name="messages",
    )
    sender = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="sent_messages",
        help_text="Null for incoming messages from contacts",
    )
    contact = models.ForeignKey(
        "contacts.Contact",
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="messages",
        help_text="Set for incoming messages from contacts",
    )

    message_type = models.IntegerField(
        choices=MessageType.choices,
        default=MessageType.INCOMING,
    )
    content_type = models.CharField(
        max_length=20,
        choices=ContentType.choices,
        default=ContentType.TEXT,
    )

    content = models.TextField(blank=True, default="")
    private = models.BooleanField(
        default=False,
        help_text="Private notes visible only to agents",
    )

    # File attachments
    attachments = models.JSONField(default=list, blank=True)

    # External message ID (from channel provider)
    external_id = models.CharField(max_length=255, blank=True, default="")

    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["created_at"]

    def __str__(self):
        sender_name = "Contact" if self.message_type == 0 else (self.sender or "System")
        return f"[{self.get_message_type_display()}] {sender_name}: {self.content[:50]}"


class CannedResponse(models.Model):
    """
    Pre-written response templates for agents.
    Scoped to an account.
    """

    account = models.ForeignKey(
        "accounts.Account",
        on_delete=models.CASCADE,
        related_name="canned_responses",
    )
    short_code = models.CharField(max_length=50)
    content = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["short_code"]

    def __str__(self):
        return f"/{self.short_code}"


class ConversationLabel(models.Model):
    """
    Pivot: Conversation ↔ Label.
    """

    conversation = models.ForeignKey(
        Conversation,
        on_delete=models.CASCADE,
        related_name="conversation_labels",
    )
    label = models.ForeignKey(
        "contacts.Label",
        on_delete=models.CASCADE,
        related_name="conversation_labels",
    )
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = ["conversation", "label"]

    def __str__(self):
        return f"Conversation #{self.conversation.pk} -- {self.label.title}"
