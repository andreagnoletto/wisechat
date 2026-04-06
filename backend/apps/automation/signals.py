"""
Signals to trigger automation rules on conversation/message events.
"""

from django.db.models.signals import post_save
from django.dispatch import receiver

from apps.conversations.models import Conversation, Message

from .engine import evaluate_rules


@receiver(post_save, sender=Conversation)
def on_conversation_save(sender, instance, created, **kwargs):
    if created:
        evaluate_rules("conversation_created", instance)
    else:
        evaluate_rules("conversation_updated", instance)


@receiver(post_save, sender=Message)
def on_message_save(sender, instance, created, **kwargs):
    if created:
        evaluate_rules("message_created", instance.conversation, instance)
