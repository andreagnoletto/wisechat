"""
Inbound webhook handlers for each channel provider.

Each provider POSTs events to /api/v1/webhooks/<provider>/<webhook_token>/.
We validate the token, parse the payload, and create Messages / Conversations.
"""

import hashlib
import hmac
import json
import logging

from django.http import HttpResponse, JsonResponse
from django.views.decorators.csrf import csrf_exempt
from django.views.decorators.http import require_GET, require_POST

from apps.contacts.models import Contact
from apps.conversations.models import Conversation, Message

from .models import Channel

logger = logging.getLogger(__name__)


def _get_channel(channel_type: str, token: str) -> Channel | None:
    try:
        return Channel.objects.select_related("account", channel_type).get(
            channel_type=channel_type,
            webhook_token=token,
            is_active=True,
        )
    except Channel.DoesNotExist:
        return None


def _get_or_create_contact(account, identifier: str, name: str = "", **extra) -> Contact:
    contact, _ = Contact.objects.get_or_create(
        account=account,
        identifier=identifier,
        defaults={"name": name or identifier, **extra},
    )
    return contact


def _get_or_create_conversation(contact: Contact, channel: Channel) -> Conversation:
    conversation = (
        Conversation.objects.filter(
            contact=contact,
            channel=channel,
            account=channel.account,
            status__in=[Conversation.Status.OPEN, Conversation.Status.PENDING],
        )
        .order_by("-created_at")
        .first()
    )
    if not conversation:
        conversation = Conversation.objects.create(
            contact=contact,
            channel=channel,
            account=channel.account,
            channel_type=channel.channel_type,
        )
    return conversation


def _create_incoming_message(
    conversation: Conversation,
    contact: Contact,
    content: str,
    content_type: str = "text",
    external_id: str = "",
) -> Message:
    return Message.objects.create(
        conversation=conversation,
        contact=contact,
        message_type=Message.MessageType.INCOMING,
        content=content,
        content_type=content_type,
        external_id=external_id,
    )


# ─── WhatsApp Cloud API ────────────────────────────────────────────────────


@csrf_exempt
@require_GET
def whatsapp_verify(request, token):
    """
    WhatsApp webhook verification (GET).
    """
    channel = _get_channel("whatsapp", token)
    if not channel:
        return HttpResponse(status=404)

    mode = request.GET.get("hub.mode")
    verify_token = request.GET.get("hub.verify_token")
    challenge = request.GET.get("hub.challenge")

    wa = channel.whatsapp
    if mode == "subscribe" and verify_token == wa.webhook_verify_token:
        return HttpResponse(challenge, content_type="text/plain")

    return HttpResponse(status=403)


@csrf_exempt
@require_POST
def whatsapp_webhook(request, token):
    """
    WhatsApp inbound message webhook (POST).
    """
    channel = _get_channel("whatsapp", token)
    if not channel:
        return JsonResponse({"error": "not found"}, status=404)

    try:
        payload = json.loads(request.body)
    except json.JSONDecodeError:
        return JsonResponse({"error": "invalid json"}, status=400)

    for entry in payload.get("entry", []):
        for change in entry.get("changes", []):
            value = change.get("value", {})
            for message in value.get("messages", []):
                sender_wa_id = message.get("from", "")
                message_body = ""

                if message.get("type") == "text":
                    message_body = message.get("text", {}).get("body", "")
                else:
                    message_body = f"[{message.get('type', 'media')}]"

                contact_info = next(
                    (
                        c
                        for c in value.get("contacts", [])
                        if c.get("wa_id") == sender_wa_id
                    ),
                    {},
                )
                contact_name = contact_info.get("profile", {}).get("name", sender_wa_id)

                contact = _get_or_create_contact(
                    channel.account,
                    identifier=sender_wa_id,
                    name=contact_name,
                    phone=sender_wa_id,
                )
                conversation = _get_or_create_conversation(contact, channel)
                _create_incoming_message(
                    conversation=conversation,
                    contact=contact,
                    content=message_body,
                    external_id=message.get("id", ""),
                )

    return JsonResponse({"status": "ok"})


# ─── Telegram ──────────────────────────────────────────────────────────────


@csrf_exempt
@require_POST
def telegram_webhook(request, token):
    """
    Telegram Bot inbound webhook.
    """
    channel = _get_channel("telegram", token)
    if not channel:
        return JsonResponse({"error": "not found"}, status=404)

    try:
        payload = json.loads(request.body)
    except json.JSONDecodeError:
        return JsonResponse({"error": "invalid json"}, status=400)

    message_data = payload.get("message") or payload.get("edited_message")
    if not message_data:
        return JsonResponse({"status": "ignored"})

    from_user = message_data.get("from", {})
    chat_id = str(message_data.get("chat", {}).get("id", ""))
    text = message_data.get("text", "")
    first_name = from_user.get("first_name", "")
    last_name = from_user.get("last_name", "")
    name = f"{first_name} {last_name}".strip() or chat_id

    contact = _get_or_create_contact(channel.account, identifier=chat_id, name=name)
    conversation = _get_or_create_conversation(contact, channel)
    _create_incoming_message(
        conversation=conversation,
        contact=contact,
        content=text,
        external_id=str(message_data.get("message_id", "")),
    )

    return JsonResponse({"status": "ok"})


# ─── Facebook Messenger ────────────────────────────────────────────────────


@csrf_exempt
@require_GET
def facebook_verify(request, token):
    """
    Facebook webhook verification (GET).
    """
    channel = _get_channel("facebook", token)
    if not channel:
        return HttpResponse(status=404)

    mode = request.GET.get("hub.mode")
    verify_token = request.GET.get("hub.verify_token")
    challenge = request.GET.get("hub.challenge")

    fb = channel.facebook
    expected = fb.app_secret[:20] if fb.app_secret else ""
    if mode == "subscribe" and verify_token == expected:
        return HttpResponse(challenge, content_type="text/plain")

    return HttpResponse(status=403)


@csrf_exempt
@require_POST
def facebook_webhook(request, token):
    """
    Facebook Messenger inbound webhook (POST).
    """
    channel = _get_channel("facebook", token)
    if not channel:
        return JsonResponse({"error": "not found"}, status=404)

    # Verify signature
    fb = channel.facebook
    if fb.app_secret:
        signature = request.headers.get("X-Hub-Signature-256", "")
        expected_sig = (
            "sha256="
            + hmac.new(
                fb.app_secret.encode(),
                request.body,
                hashlib.sha256,
            ).hexdigest()
        )
        if not hmac.compare_digest(signature, expected_sig):
            return JsonResponse({"error": "invalid signature"}, status=403)

    try:
        payload = json.loads(request.body)
    except json.JSONDecodeError:
        return JsonResponse({"error": "invalid json"}, status=400)

    for entry in payload.get("entry", []):
        for messaging in entry.get("messaging", []):
            sender_id = messaging.get("sender", {}).get("id", "")
            message = messaging.get("message", {})
            text = message.get("text", "")

            if not sender_id or sender_id == fb.page_id:
                continue

            contact = _get_or_create_contact(channel.account, identifier=sender_id, name=sender_id)
            conversation = _get_or_create_conversation(contact, channel)
            _create_incoming_message(
                conversation=conversation,
                contact=contact,
                content=text or "[attachment]",
                external_id=message.get("mid", ""),
            )

    return JsonResponse({"status": "ok"})


# ─── Email (incoming -- called by Celery task that polls IMAP) ──────────────


@csrf_exempt
@require_POST
def email_webhook(request, token):
    """
    Internal endpoint called by the IMAP polling Celery task.
    """
    channel = _get_channel("email", token)
    if not channel:
        return JsonResponse({"error": "not found"}, status=404)

    try:
        payload = json.loads(request.body)
    except json.JSONDecodeError:
        return JsonResponse({"error": "invalid json"}, status=400)

    from_email = payload.get("from_email", "")
    from_name = payload.get("from_name", from_email)
    subject = payload.get("subject", "")
    body = payload.get("body", "")
    message_id = payload.get("message_id", "")

    contact = _get_or_create_contact(
        channel.account,
        identifier=from_email,
        name=from_name,
        email=from_email,
    )
    conversation = _get_or_create_conversation(contact, channel)
    if subject and not conversation.subject:
        conversation.subject = subject
        conversation.save(update_fields=["subject"])

    _create_incoming_message(
        conversation=conversation,
        contact=contact,
        content=body,
        external_id=message_id,
    )

    return JsonResponse({"status": "ok"})


# ─── Web Widget (public REST endpoint for website visitors) ────────────────


@csrf_exempt
@require_POST
def web_widget_webhook(request, token):
    """
    Inbound message from the website widget (public, unauthenticated).
    """
    channel = _get_channel("web_widget", token)
    if not channel:
        return JsonResponse({"error": "not found"}, status=404)

    try:
        payload = json.loads(request.body)
    except json.JSONDecodeError:
        return JsonResponse({"error": "invalid json"}, status=400)

    visitor_id = payload.get("visitor_id", "")
    visitor_name = payload.get("name", "Visitor")
    visitor_email = payload.get("email", "")
    content = payload.get("content", "")

    if not visitor_id or not content:
        return JsonResponse({"error": "visitor_id and content required"}, status=400)

    contact = _get_or_create_contact(
        channel.account,
        identifier=visitor_id,
        name=visitor_name,
        email=visitor_email,
    )
    conversation = _get_or_create_conversation(contact, channel)
    msg = _create_incoming_message(
        conversation=conversation,
        contact=contact,
        content=content,
    )

    return JsonResponse(
        {
            "status": "ok",
            "conversation_id": conversation.pk,
            "message_id": msg.pk,
        }
    )


# ─── WAHA (WhatsApp HTTP API) ──────────────────────────────────────────────


@csrf_exempt
@require_POST
def waha_webhook(request, token):
    """
    Inbound webhook from WAHA (WhatsApp HTTP API).
    WAHA sends events like message, message.any, session.status etc.
    """
    channel = _get_channel("whatsapp", token)
    if not channel:
        return JsonResponse({"error": "not found"}, status=404)

    try:
        payload = json.loads(request.body)
    except json.JSONDecodeError:
        return JsonResponse({"error": "invalid json"}, status=400)

    event = payload.get("event", "")

    # Only handle incoming messages
    if event not in ("message", "message.any"):
        return JsonResponse({"status": "ignored"})

    message_data = payload.get("payload", {})
    if not message_data:
        return JsonResponse({"status": "ignored"})

    # Skip outgoing messages
    if message_data.get("fromMe", False):
        return JsonResponse({"status": "ignored"})

    chat_id = message_data.get("from", "")
    # WAHA chat_id format: "5511999999999@c.us"
    phone = chat_id.replace("@c.us", "").replace("@s.whatsapp.net", "")

    body_text = ""
    if message_data.get("body"):
        body_text = message_data["body"]
    elif message_data.get("type") == "chat":
        body_text = message_data.get("body", "")
    else:
        body_text = f"[{message_data.get('type', 'media')}]"

    contact_name = message_data.get("_data", {}).get("notifyName", phone)

    contact = _get_or_create_contact(
        channel.account,
        identifier=phone,
        name=contact_name,
        phone=phone,
    )
    conversation = _get_or_create_conversation(contact, channel)
    _create_incoming_message(
        conversation=conversation,
        contact=contact,
        content=body_text,
        external_id=message_data.get("id", {}).get("id", "") if isinstance(message_data.get("id"), dict) else str(message_data.get("id", "")),
    )

    return JsonResponse({"status": "ok"})
