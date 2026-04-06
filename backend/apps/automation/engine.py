"""
Automation engine -- evaluates rules against events and executes actions.
"""

import json
import logging
from urllib.request import Request, urlopen

from django.utils import timezone

from apps.conversations.models import Conversation, ConversationLabel, Message

from .models import AutomationAction, AutomationCondition, AutomationRule

logger = logging.getLogger(__name__)


def evaluate_rules(event_type: str, conversation: Conversation, message: Message | None = None):
    """
    Find active rules matching this event type, evaluate conditions,
    and execute actions for rules that pass.
    """
    rules = AutomationRule.objects.filter(
        event_type=event_type,
        is_active=True,
    ).prefetch_related("conditions", "actions")

    for rule in rules:
        if _check_conditions(rule, conversation, message):
            logger.info("Automation rule matched: %s (id=%d)", rule.name, rule.pk)
            _execute_actions(rule, conversation, message)


def _check_conditions(
    rule: AutomationRule,
    conversation: Conversation,
    message: Message | None,
) -> bool:
    """
    All conditions must pass (AND logic).
    """
    for cond in rule.conditions.all():
        if not _evaluate_condition(cond, conversation, message):
            return False
    return True


def _get_attribute_value(
    cond: AutomationCondition,
    conversation: Conversation,
    message: Message | None,
) -> str | None:
    """
    Resolve the attribute value from the conversation/message context.
    """
    attr = cond.attribute
    if attr == "status":
        return conversation.status
    if attr == "priority":
        return str(conversation.priority)
    if attr == "channel_type":
        return conversation.channel_type
    if attr == "assignee_id":
        return str(conversation.assignee_id) if conversation.assignee_id else None
    if attr == "team_id":
        return str(conversation.team_id) if conversation.team_id else None
    if attr == "content" and message:
        return message.content
    if attr == "contact_email":
        return conversation.contact.email if conversation.contact else None
    if attr == "contact_phone":
        return conversation.contact.phone if conversation.contact else None
    return None


def _evaluate_condition(
    cond: AutomationCondition,
    conversation: Conversation,
    message: Message | None,
) -> bool:
    actual = _get_attribute_value(cond, conversation, message)
    op = cond.operator
    expected = cond.value

    if op == "is_present":
        return actual is not None and actual != ""
    if op == "is_not_present":
        return actual is None or actual == ""
    if actual is None:
        return False
    if op == "equal":
        return str(actual).lower() == expected.lower()
    if op == "not_equal":
        return str(actual).lower() != expected.lower()
    if op == "contains":
        return expected.lower() in str(actual).lower()
    if op == "not_contains":
        return expected.lower() not in str(actual).lower()
    return False


def _execute_actions(
    rule: AutomationRule,
    conversation: Conversation,
    message: Message | None,
):
    for action in rule.actions.all():
        try:
            _execute_action(action, conversation, message)
        except Exception:
            logger.exception(
                "Error executing action %s for rule %s",
                action.action_type,
                rule.name,
            )


def _execute_action(
    action: AutomationAction,
    conversation: Conversation,
    message: Message | None,
):
    params = action.params or {}
    action_type = action.action_type

    if action_type == "assign_agent":
        from django.contrib.auth import get_user_model
        User = get_user_model()
        agent_id = params.get("agent_id")
        if agent_id:
            try:
                agent = User.objects.get(pk=agent_id)
                conversation.assignee = agent
                conversation.save(update_fields=["assignee"])
            except User.DoesNotExist:
                pass

    elif action_type == "assign_team":
        from apps.agents.models import Team
        team_id = params.get("team_id")
        if team_id:
            try:
                team = Team.objects.get(pk=team_id)
                conversation.team = team
                conversation.save(update_fields=["team"])
            except Team.DoesNotExist:
                pass

    elif action_type == "set_priority":
        priority = params.get("priority")
        if priority is not None:
            conversation.priority = int(priority)
            conversation.save(update_fields=["priority"])

    elif action_type == "add_label":
        from apps.contacts.models import Label
        label_name = params.get("label")
        if label_name:
            label, _ = Label.objects.get_or_create(name=label_name)
            ConversationLabel.objects.get_or_create(
                conversation=conversation,
                label=label,
            )

    elif action_type == "send_message":
        msg_content = params.get("message", "")
        if msg_content:
            Message.objects.create(
                conversation=conversation,
                message_type=Message.MessageType.OUTGOING,
                content=msg_content,
                content_type="text",
            )

    elif action_type == "resolve":
        conversation.status = Conversation.Status.RESOLVED
        conversation.resolved_at = timezone.now()
        conversation.save(update_fields=["status", "resolved_at"])

    elif action_type == "mute":
        conversation.snoozed_until = timezone.now() + timezone.timedelta(days=365)
        conversation.status = Conversation.Status.SNOOZED
        conversation.save(update_fields=["status", "snoozed_until"])

    elif action_type == "send_webhook":
        webhook_url = params.get("url", "")
        if webhook_url:
            payload = {
                "event": "automation_triggered",
                "conversation_id": conversation.pk,
                "rule_id": action.rule_id,
            }
            try:
                data = json.dumps(payload).encode()
                req = Request(webhook_url, data=data, method="POST")
                req.add_header("Content-Type", "application/json")
                urlopen(req, timeout=10)
            except Exception:
                logger.exception("Webhook send failed: %s", webhook_url)
