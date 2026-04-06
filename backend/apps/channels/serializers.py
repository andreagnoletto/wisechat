from rest_framework import serializers

from .models import (
    Channel,
    EmailChannel,
    FacebookChannel,
    TelegramChannel,
    WebWidgetChannel,
    WhatsAppChannel,
)


class WebWidgetChannelSerializer(serializers.ModelSerializer):
    class Meta:
        model = WebWidgetChannel
        exclude = ("id", "channel")


class WhatsAppChannelSerializer(serializers.ModelSerializer):
    class Meta:
        model = WhatsAppChannel
        exclude = ("id", "channel")
        extra_kwargs = {
            "api_key": {"write_only": True},
            "waha_api_key": {"write_only": True},
        }


class EmailChannelSerializer(serializers.ModelSerializer):
    class Meta:
        model = EmailChannel
        exclude = ("id", "channel")
        extra_kwargs = {
            "imap_password": {"write_only": True},
            "smtp_password": {"write_only": True},
        }


class TelegramChannelSerializer(serializers.ModelSerializer):
    class Meta:
        model = TelegramChannel
        exclude = ("id", "channel")
        extra_kwargs = {"bot_token": {"write_only": True}}


class FacebookChannelSerializer(serializers.ModelSerializer):
    class Meta:
        model = FacebookChannel
        exclude = ("id", "channel")
        extra_kwargs = {
            "page_access_token": {"write_only": True},
            "app_secret": {"write_only": True},
        }


class ChannelSerializer(serializers.ModelSerializer):
    web_widget = WebWidgetChannelSerializer(required=False)
    whatsapp = WhatsAppChannelSerializer(required=False)
    email_config = EmailChannelSerializer(required=False)
    telegram = TelegramChannelSerializer(required=False)
    facebook = FacebookChannelSerializer(required=False)

    class Meta:
        model = Channel
        fields = (
            "id",
            "name",
            "channel_type",
            "is_active",
            "webhook_token",
            "greeting_message",
            "auto_assignment",
            "created_at",
            "updated_at",
            "web_widget",
            "whatsapp",
            "email_config",
            "telegram",
            "facebook",
        )
        read_only_fields = ("webhook_token", "created_at", "updated_at")

    # Maps channel_type → (related name, serializer, model)
    _TYPE_MAP = {
        "web_widget": ("web_widget", WebWidgetChannelSerializer, WebWidgetChannel),
        "whatsapp": ("whatsapp", WhatsAppChannelSerializer, WhatsAppChannel),
        "email": ("email_config", EmailChannelSerializer, EmailChannel),
        "telegram": ("telegram", TelegramChannelSerializer, TelegramChannel),
        "facebook": ("facebook", FacebookChannelSerializer, FacebookChannel),
    }

    def create(self, validated_data):
        channel_type = validated_data.get("channel_type")
        config_data = None
        related_name = None
        model_cls = None

        if channel_type in self._TYPE_MAP:
            related_name, _, model_cls = self._TYPE_MAP[channel_type]
            config_data = validated_data.pop(related_name, None)

        # Remove any other nested data that doesn't match channel_type
        for key in ("web_widget", "whatsapp", "email_config", "telegram", "facebook"):
            validated_data.pop(key, None)

        channel = Channel.objects.create(**validated_data)

        if config_data and model_cls:
            model_cls.objects.create(channel=channel, **config_data)

        return channel

    def update(self, instance, validated_data):
        channel_type = instance.channel_type

        if channel_type in self._TYPE_MAP:
            related_name, _, model_cls = self._TYPE_MAP[channel_type]
            config_data = validated_data.pop(related_name, None)

            if config_data:
                config_obj, _ = model_cls.objects.get_or_create(channel=instance)
                for attr, value in config_data.items():
                    setattr(config_obj, attr, value)
                config_obj.save()

        # Remove any other nested data
        for key in ("web_widget", "whatsapp", "email_config", "telegram", "facebook"):
            validated_data.pop(key, None)

        for attr, value in validated_data.items():
            setattr(instance, attr, value)
        instance.save()

        return instance


class ChannelListSerializer(serializers.ModelSerializer):
    class Meta:
        model = Channel
        fields = (
            "id",
            "name",
            "channel_type",
            "is_active",
            "auto_assignment",
            "created_at",
        )
