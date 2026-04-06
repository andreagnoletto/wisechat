"""
WebSocket URL routing.
"""

from django.urls import path

from apps.conversations.consumers import ConversationConsumer

websocket_urlpatterns = [
    path("ws/conversation/<int:conversation_id>/", ConversationConsumer.as_asgi()),
]
