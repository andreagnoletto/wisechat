from rest_framework.routers import DefaultRouter

from django.urls import path

from . import webhooks
from .views import ChannelViewSet

router = DefaultRouter()
router.register(r"channels", ChannelViewSet, basename="channel")

urlpatterns = [
    # ── Webhooks (public, unauthenticated) ─────────────────────────────────
    path(
        "webhooks/whatsapp/<str:token>/",
        webhooks.whatsapp_webhook,
        name="webhook-whatsapp",
    ),
    path(
        "webhooks/whatsapp/<str:token>/verify/",
        webhooks.whatsapp_verify,
        name="webhook-whatsapp-verify",
    ),
    path(
        "webhooks/telegram/<str:token>/",
        webhooks.telegram_webhook,
        name="webhook-telegram",
    ),
    path(
        "webhooks/facebook/<str:token>/",
        webhooks.facebook_webhook,
        name="webhook-facebook",
    ),
    path(
        "webhooks/facebook/<str:token>/verify/",
        webhooks.facebook_verify,
        name="webhook-facebook-verify",
    ),
    path(
        "webhooks/email/<str:token>/",
        webhooks.email_webhook,
        name="webhook-email",
    ),
    path(
        "webhooks/widget/<str:token>/",
        webhooks.web_widget_webhook,
        name="webhook-web-widget",
    ),
    path(
        "webhooks/waha/<str:token>/",
        webhooks.waha_webhook,
        name="webhook-waha",
    ),
] + router.urls
