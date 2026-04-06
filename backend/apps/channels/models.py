"""
Channel models -- omnichannel inbox definitions.
Each Channel subclass represents a different messaging provider.
"""

import secrets

from django.db import models


class Channel(models.Model):
    """
    Base channel / inbox -- every provider inherits from this.
    Scoped to an account.
    """

    account = models.ForeignKey(
        "accounts.Account",
        on_delete=models.CASCADE,
        related_name="channels",
    )

    class ChannelType(models.TextChoices):
        WEB_WIDGET = "web_widget", "Web Widget"
        WHATSAPP = "whatsapp", "WhatsApp"
        EMAIL = "email", "E-mail"
        TELEGRAM = "telegram", "Telegram"
        FACEBOOK = "facebook", "Facebook Messenger"
        API = "api", "API"

    name = models.CharField(max_length=255)
    channel_type = models.CharField(
        max_length=30,
        choices=ChannelType.choices,
        db_index=True,
    )
    is_active = models.BooleanField(default=True)

    # Webhook verification token (auto-generated)
    webhook_token = models.CharField(
        max_length=64,
        unique=True,
        editable=False,
    )

    greeting_message = models.TextField(blank=True, default="")
    auto_assignment = models.BooleanField(
        default=True,
        help_text="Automatically assign conversations to agents via round-robin",
    )

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["-created_at"]

    def __str__(self):
        return f"{self.name} ({self.get_channel_type_display()})"

    def save(self, *args, **kwargs):
        if not self.webhook_token:
            self.webhook_token = secrets.token_urlsafe(48)
        super().save(*args, **kwargs)


# ─── Provider-specific channels ────────────────────────────────────────────


class WebWidgetChannel(models.Model):
    """
    Website live-chat widget configuration.
    """

    channel = models.OneToOneField(
        Channel,
        on_delete=models.CASCADE,
        related_name="web_widget",
    )

    website_url = models.URLField()
    welcome_title = models.CharField(max_length=255, default="Olá!")
    welcome_tagline = models.CharField(
        max_length=500,
        default="Estamos aqui para ajudá-lo. Envie uma mensagem!",
    )
    widget_color = models.CharField(max_length=7, default="#1F93FF")
    reply_time = models.CharField(
        max_length=30,
        choices=[
            ("minutes", "Em poucos minutos"),
            ("hours", "Em poucas horas"),
            ("days", "Em um dia"),
        ],
        default="minutes",
    )
    pre_chat_form_enabled = models.BooleanField(default=True)

    hmac_token = models.CharField(
        max_length=64,
        blank=True,
        default="",
        help_text="HMAC token for identity validation",
    )

    def __str__(self):
        return f"WebWidget: {self.channel.name}"

    def save(self, *args, **kwargs):
        if not self.hmac_token:
            self.hmac_token = secrets.token_urlsafe(32)
        super().save(*args, **kwargs)


class WhatsAppChannel(models.Model):
    """
    WhatsApp Business API configuration.
    Supports two providers: Meta Cloud API and WAHA (WhatsApp HTTP API).
    """

    class Provider(models.TextChoices):
        META = "meta", "Meta Cloud API"
        WAHA = "waha", "WAHA (WhatsApp HTTP API)"

    channel = models.OneToOneField(
        Channel,
        on_delete=models.CASCADE,
        related_name="whatsapp",
    )

    provider = models.CharField(
        max_length=10,
        choices=Provider.choices,
        default="meta",
    )

    phone_number = models.CharField(max_length=20)

    # Meta Cloud API fields
    phone_number_id = models.CharField(max_length=100, blank=True, default="")
    business_account_id = models.CharField(max_length=100, blank=True, default="")
    api_key = models.CharField(max_length=500, blank=True, default="")
    webhook_verify_token = models.CharField(max_length=100, blank=True, default="")

    # WAHA fields
    waha_url = models.URLField(
        blank=True, default="",
        help_text="URL do servidor WAHA, ex: http://waha:3000",
    )
    waha_api_key = models.CharField(
        max_length=500, blank=True, default="",
        help_text="API key para autenticação no WAHA",
    )
    waha_session = models.CharField(
        max_length=100, blank=True, default="default",
        help_text="Nome da sessão WAHA",
    )

    def __str__(self):
        return f"WhatsApp ({self.get_provider_display()}): {self.phone_number}"


class EmailChannel(models.Model):
    """
    Email channel -- IMAP inbound + SMTP outbound.
    """

    channel = models.OneToOneField(
        Channel,
        on_delete=models.CASCADE,
        related_name="email_config",
    )

    email = models.EmailField()
    imap_host = models.CharField(max_length=255)
    imap_port = models.IntegerField(default=993)
    imap_login = models.CharField(max_length=255)
    imap_password = models.CharField(max_length=500)
    imap_enable_ssl = models.BooleanField(default=True)

    smtp_host = models.CharField(max_length=255)
    smtp_port = models.IntegerField(default=587)
    smtp_login = models.CharField(max_length=255)
    smtp_password = models.CharField(max_length=500)
    smtp_enable_starttls = models.BooleanField(default=True)

    def __str__(self):
        return f"Email: {self.email}"


class TelegramChannel(models.Model):
    """
    Telegram Bot configuration.
    """

    channel = models.OneToOneField(
        Channel,
        on_delete=models.CASCADE,
        related_name="telegram",
    )

    bot_token = models.CharField(max_length=255)
    bot_username = models.CharField(max_length=255, blank=True, default="")

    def __str__(self):
        return f"Telegram: @{self.bot_username}"


class FacebookChannel(models.Model):
    """
    Facebook Messenger / Instagram via Meta Graph API.
    """

    channel = models.OneToOneField(
        Channel,
        on_delete=models.CASCADE,
        related_name="facebook",
    )

    page_id = models.CharField(max_length=100)
    page_access_token = models.CharField(max_length=500)
    app_id = models.CharField(max_length=100, blank=True, default="")
    app_secret = models.CharField(max_length=255, blank=True, default="")

    def __str__(self):
        return f"Facebook: {self.page_id}"
