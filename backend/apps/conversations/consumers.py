import json

from channels.db import database_sync_to_async
from channels.generic.websocket import AsyncJsonWebsocketConsumer


class ConversationConsumer(AsyncJsonWebsocketConsumer):
    """
    WebSocket consumer for real-time conversation updates.
    Clients join a room per conversation and receive new messages,
    status changes, and typing indicators.
    """

    async def connect(self):
        self.conversation_id = self.scope["url_route"]["kwargs"]["conversation_id"]
        self.room_group = f"conversation_{self.conversation_id}"

        user = self.scope.get("user")
        if not user or user.is_anonymous:
            await self.close()
            return

        await self.channel_layer.group_add(self.room_group, self.channel_name)
        await self.accept()

    async def disconnect(self, close_code):
        await self.channel_layer.group_discard(self.room_group, self.channel_name)

    # ── Receive from WebSocket client ────────────────────────────

    async def receive_json(self, content, **kwargs):
        msg_type = content.get("type")

        if msg_type == "message":
            message_data = await self._save_message(content)
            await self.channel_layer.group_send(
                self.room_group,
                {"type": "chat.message", "data": message_data},
            )

        elif msg_type == "typing":
            user = self.scope["user"]
            await self.channel_layer.group_send(
                self.room_group,
                {
                    "type": "chat.typing",
                    "data": {
                        "user_id": user.id,
                        "user_name": user.get_full_name() or user.username,
                        "is_typing": content.get("is_typing", True),
                    },
                },
            )

    # ── Group event handlers (sent TO WebSocket client) ──────────

    async def chat_message(self, event):
        await self.send_json({"type": "message", "data": event["data"]})

    async def chat_typing(self, event):
        await self.send_json({"type": "typing", "data": event["data"]})

    async def chat_status(self, event):
        await self.send_json({"type": "status_change", "data": event["data"]})

    async def chat_assignment(self, event):
        await self.send_json({"type": "assignment", "data": event["data"]})

    # ── Helpers ───────────────────────────────────────────────────

    @database_sync_to_async
    def _save_message(self, content):
        from .models import Message
        from .serializers import MessageSerializer

        msg = Message.objects.create(
            conversation_id=self.conversation_id,
            sender=self.scope["user"],
            message_type=Message.MessageType.OUTGOING,
            content=content.get("content", ""),
            content_type=content.get("content_type", "text"),
            private=content.get("private", False),
        )
        return MessageSerializer(msg).data
