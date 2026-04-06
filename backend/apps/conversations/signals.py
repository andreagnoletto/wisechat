from asgiref.sync import async_to_sync
from channels.layers import get_channel_layer
from django.db.models.signals import post_save
from django.dispatch import receiver

from .models import Conversation, Message
from .serializers import MessageSerializer


@receiver(post_save, sender=Message)
def broadcast_new_message(sender, instance, created, **kwargs):
    """Broadcast new messages to the conversation WebSocket group."""
    if not created:
        return

    channel_layer = get_channel_layer()
    group = f"conversation_{instance.conversation_id}"
    data = MessageSerializer(instance).data

    async_to_sync(channel_layer.group_send)(
        group,
        {"type": "chat.message", "data": data},
    )


@receiver(post_save, sender=Conversation)
def broadcast_conversation_update(sender, instance, created, update_fields, **kwargs):
    """Broadcast status and assignment changes to the conversation group."""
    if created:
        return

    channel_layer = get_channel_layer()
    group = f"conversation_{instance.pk}"

    if update_fields and "status" in update_fields:
        async_to_sync(channel_layer.group_send)(
            group,
            {
                "type": "chat.status",
                "data": {
                    "conversation_id": instance.pk,
                    "status": instance.status,
                },
            },
        )

    if update_fields and "assignee_id" in update_fields:
        assignee_name = None
        if instance.assignee:
            assignee_name = (
                instance.assignee.get_full_name() or instance.assignee.username
            )
        async_to_sync(channel_layer.group_send)(
            group,
            {
                "type": "chat.assignment",
                "data": {
                    "conversation_id": instance.pk,
                    "assignee_id": instance.assignee_id,
                    "assignee_name": assignee_name,
                },
            },
        )
