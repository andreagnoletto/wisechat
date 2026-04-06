from django.contrib import admin

from .models import CannedResponse, Conversation, ConversationLabel, Message


class MessageInline(admin.TabularInline):
    model = Message
    extra = 0
    readonly_fields = ("created_at",)
    fields = ("message_type", "content_type", "content", "sender", "contact", "private", "created_at")


class ConversationLabelInline(admin.TabularInline):
    model = ConversationLabel
    extra = 1


@admin.register(Conversation)
class ConversationAdmin(admin.ModelAdmin):
    list_display = ("pk", "contact", "status", "priority", "assignee", "channel_type", "last_activity_at")
    list_filter = ("status", "priority", "channel_type")
    search_fields = ("contact__name", "subject")
    raw_id_fields = ("contact", "assignee", "team")
    inlines = [MessageInline, ConversationLabelInline]


@admin.register(Message)
class MessageAdmin(admin.ModelAdmin):
    list_display = ("pk", "conversation", "message_type", "content_type", "sender", "private", "created_at")
    list_filter = ("message_type", "content_type", "private")
    search_fields = ("content",)
    raw_id_fields = ("conversation", "sender", "contact")


@admin.register(CannedResponse)
class CannedResponseAdmin(admin.ModelAdmin):
    list_display = ("short_code", "content", "updated_at")
    search_fields = ("short_code", "content")
