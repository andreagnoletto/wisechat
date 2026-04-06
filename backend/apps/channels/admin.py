from django.contrib import admin

from .models import (
    Channel,
    EmailChannel,
    FacebookChannel,
    TelegramChannel,
    WebWidgetChannel,
    WhatsAppChannel,
)


class WebWidgetInline(admin.StackedInline):
    model = WebWidgetChannel
    extra = 0


class WhatsAppInline(admin.StackedInline):
    model = WhatsAppChannel
    extra = 0


class EmailInline(admin.StackedInline):
    model = EmailChannel
    extra = 0


class TelegramInline(admin.StackedInline):
    model = TelegramChannel
    extra = 0


class FacebookInline(admin.StackedInline):
    model = FacebookChannel
    extra = 0


@admin.register(Channel)
class ChannelAdmin(admin.ModelAdmin):
    list_display = ("name", "channel_type", "is_active", "created_at")
    list_filter = ("channel_type", "is_active")
    search_fields = ("name",)
    readonly_fields = ("webhook_token",)
    inlines = [
        WebWidgetInline,
        WhatsAppInline,
        EmailInline,
        TelegramInline,
        FacebookInline,
    ]
