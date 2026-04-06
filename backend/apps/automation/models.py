"""
Automation models -- rule-based triggers for conversations and messages.
"""

from django.conf import settings
from django.db import models


class AutomationRule(models.Model):
    """
    A rule that fires when certain events + conditions are met.
    Scoped to an account.
    """

    account = models.ForeignKey(
        "accounts.Account",
        on_delete=models.CASCADE,
        related_name="automation_rules",
    )

    class EventType(models.TextChoices):
        CONVERSATION_CREATED = "conversation_created", "Conversation Created"
        CONVERSATION_UPDATED = "conversation_updated", "Conversation Updated"
        MESSAGE_CREATED = "message_created", "Message Created"

    name = models.CharField(max_length=255)
    description = models.TextField(blank=True, default="")
    event_type = models.CharField(
        max_length=30,
        choices=EventType.choices,
        db_index=True,
    )
    is_active = models.BooleanField(default=True)
    priority = models.IntegerField(
        default=0,
        help_text="Rules with lower numbers run first",
    )

    created_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
    )

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["priority", "-created_at"]

    def __str__(self):
        return f"{self.name} ({self.get_event_type_display()})"


class AutomationCondition(models.Model):
    """
    A single condition within a rule (AND logic between conditions).
    """

    class Attribute(models.TextChoices):
        STATUS = "status", "Status"
        PRIORITY = "priority", "Priority"
        CHANNEL_TYPE = "channel_type", "Channel Type"
        ASSIGNEE_ID = "assignee_id", "Assignee"
        TEAM_ID = "team_id", "Team"
        CONTENT = "content", "Message Content"
        CONTACT_EMAIL = "contact_email", "Contact Email"
        CONTACT_PHONE = "contact_phone", "Contact Phone"

    class Operator(models.TextChoices):
        EQUAL = "equal", "Equal"
        NOT_EQUAL = "not_equal", "Not Equal"
        CONTAINS = "contains", "Contains"
        NOT_CONTAINS = "not_contains", "Does Not Contain"
        IS_PRESENT = "is_present", "Is Present"
        IS_NOT_PRESENT = "is_not_present", "Is Not Present"

    rule = models.ForeignKey(
        AutomationRule,
        on_delete=models.CASCADE,
        related_name="conditions",
    )
    attribute = models.CharField(max_length=30, choices=Attribute.choices)
    operator = models.CharField(max_length=20, choices=Operator.choices)
    value = models.CharField(
        max_length=500,
        blank=True,
        default="",
        help_text="Value to compare against. Empty for is_present/is_not_present.",
    )

    class Meta:
        ordering = ["pk"]

    def __str__(self):
        return f"{self.attribute} {self.operator} {self.value}"


class AutomationAction(models.Model):
    """
    An action to execute when the rule triggers.
    """

    class ActionType(models.TextChoices):
        ASSIGN_AGENT = "assign_agent", "Assign Agent"
        ASSIGN_TEAM = "assign_team", "Assign Team"
        SET_PRIORITY = "set_priority", "Set Priority"
        ADD_LABEL = "add_label", "Add Label"
        SEND_MESSAGE = "send_message", "Send Auto-Reply"
        RESOLVE = "resolve", "Resolve Conversation"
        MUTE = "mute", "Mute Conversation"
        SEND_WEBHOOK = "send_webhook", "Send Webhook"

    rule = models.ForeignKey(
        AutomationRule,
        on_delete=models.CASCADE,
        related_name="actions",
    )
    action_type = models.CharField(max_length=30, choices=ActionType.choices)
    params = models.JSONField(
        default=dict,
        blank=True,
        help_text='Action parameters, e.g. {"agent_id": 1} or {"message": "Olá!"}',
    )

    class Meta:
        ordering = ["pk"]

    def __str__(self):
        return f"{self.get_action_type_display()} → {self.params}"
