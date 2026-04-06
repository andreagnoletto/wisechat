from rest_framework import serializers

from apps.agents.serializers import UserSerializer
from apps.contacts.serializers import ContactListSerializer, LabelSerializer

from .models import CannedResponse, Conversation, ConversationLabel, Message


class MessageSerializer(serializers.ModelSerializer):
    sender_name = serializers.SerializerMethodField()

    class Meta:
        model = Message
        fields = (
            "id", "conversation", "sender", "sender_name", "contact",
            "message_type", "content_type", "content", "private",
            "attachments", "external_id", "created_at",
        )
        read_only_fields = ("id", "sender", "created_at")

    def get_sender_name(self, obj):
        if obj.sender:
            return obj.sender.get_full_name() or obj.sender.username
        if obj.contact:
            return obj.contact.name
        return None


class ConversationSerializer(serializers.ModelSerializer):
    contact = ContactListSerializer(read_only=True)
    contact_id = serializers.IntegerField(write_only=True)
    assignee = UserSerializer(read_only=True)
    assignee_id = serializers.IntegerField(
        write_only=True, required=False, allow_null=True,
    )
    labels = LabelSerializer(
        source="conversation_labels__label", many=True, read_only=True,
    )
    last_message = serializers.SerializerMethodField()

    class Meta:
        model = Conversation
        fields = (
            "id", "contact", "contact_id",
            "assignee", "assignee_id", "team",
            "status", "priority", "channel_type", "subject",
            "first_reply_at", "resolved_at", "snoozed_until",
            "last_activity_at", "created_at",
            "labels", "last_message",
        )
        read_only_fields = (
            "id", "first_reply_at", "resolved_at",
            "last_activity_at", "created_at",
        )

    def get_last_message(self, obj):
        msg = obj.messages.order_by("-created_at").first()
        if msg:
            return MessageSerializer(msg).data
        return None


class ConversationListSerializer(serializers.ModelSerializer):
    """Lighter serializer for list views."""

    contact_name = serializers.CharField(source="contact.name", read_only=True)
    assignee_name = serializers.SerializerMethodField()
    last_message_preview = serializers.SerializerMethodField()

    class Meta:
        model = Conversation
        fields = (
            "id", "contact_name", "assignee_name",
            "status", "priority", "channel_type",
            "last_activity_at", "created_at",
            "last_message_preview",
        )

    def get_assignee_name(self, obj):
        if obj.assignee:
            return obj.assignee.get_full_name() or obj.assignee.username
        return None

    def get_last_message_preview(self, obj):
        msg = obj.messages.order_by("-created_at").only("content", "created_at").first()
        if msg:
            return {"content": msg.content[:120], "created_at": msg.created_at}
        return None


class CannedResponseSerializer(serializers.ModelSerializer):
    class Meta:
        model = CannedResponse
        fields = ("id", "short_code", "content", "created_at", "updated_at")
        read_only_fields = ("id", "created_at", "updated_at")


class ConversationLabelSerializer(serializers.ModelSerializer):
    label_title = serializers.CharField(source="label.title", read_only=True)

    class Meta:
        model = ConversationLabel
        fields = ("id", "conversation", "label", "label_title", "created_at")
        read_only_fields = ("id", "created_at")
