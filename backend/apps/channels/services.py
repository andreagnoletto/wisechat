"""
Outbound message services -- send messages via each channel provider.
"""

import json
import logging
from urllib.request import Request, urlopen

from .models import Channel

logger = logging.getLogger(__name__)


class ChannelSendError(Exception):
    pass


def send_message(channel: Channel, contact_identifier: str, text: str) -> dict:
    """
    Dispatch an outbound message through the appropriate channel provider.
    Returns provider-specific response data.
    """
    handlers = {
        "whatsapp": _send_whatsapp,
        "telegram": _send_telegram,
        "facebook": _send_facebook,
        "email": _send_email,
        "web_widget": _send_web_widget,
    }
    handler = handlers.get(channel.channel_type)
    if not handler:
        raise ChannelSendError(f"No send handler for channel type: {channel.channel_type}")
    return handler(channel, contact_identifier, text)


def _send_whatsapp(channel: Channel, to: str, text: str) -> dict:
    wa = channel.whatsapp
    if wa.provider == "waha":
        return _send_whatsapp_waha(wa, to, text)
    return _send_whatsapp_meta(wa, to, text)


def _send_whatsapp_meta(wa, to: str, text: str) -> dict:
    url = f"https://graph.facebook.com/v21.0/{wa.phone_number_id}/messages"
    payload = {
        "messaging_product": "whatsapp",
        "to": to,
        "type": "text",
        "text": {"body": text},
    }
    return _post_json(url, payload, headers={"Authorization": f"Bearer {wa.api_key}"})


def _send_whatsapp_waha(wa, to: str, text: str) -> dict:
    base = wa.waha_url.rstrip("/")
    session = wa.waha_session or "default"
    url = f"{base}/api/sendText"
    payload = {
        "chatId": f"{to}@c.us" if "@" not in to else to,
        "text": text,
        "session": session,
    }
    headers = {}
    if wa.waha_api_key:
        headers["Authorization"] = f"Bearer {wa.waha_api_key}"
    return _post_json(url, payload, headers=headers)


def _send_telegram(channel: Channel, chat_id: str, text: str) -> dict:
    tg = channel.telegram
    url = f"https://api.telegram.org/bot{tg.bot_token}/sendMessage"
    payload = {"chat_id": chat_id, "text": text, "parse_mode": "HTML"}
    return _post_json(url, payload)


def _send_facebook(channel: Channel, recipient_id: str, text: str) -> dict:
    fb = channel.facebook
    url = f"https://graph.facebook.com/v21.0/me/messages?access_token={fb.page_access_token}"
    payload = {
        "recipient": {"id": recipient_id},
        "message": {"text": text},
    }
    return _post_json(url, payload)


def _send_email(channel: Channel, to_email: str, text: str) -> dict:
    """
    Send an email reply via SMTP. Uses Django's email backend.
    """
    from django.core.mail import EmailMessage as DjangoEmail

    email_config = channel.email_config
    email = DjangoEmail(
        subject="Re: Support",
        body=text,
        from_email=email_config.email,
        to=[to_email],
    )
    # Configure SMTP connection dynamically
    from django.core.mail import get_connection

    connection = get_connection(
        host=email_config.smtp_host,
        port=email_config.smtp_port,
        username=email_config.smtp_login,
        password=email_config.smtp_password,
        use_tls=email_config.smtp_enable_starttls,
    )
    email.connection = connection
    email.send()
    return {"status": "sent", "to": to_email}


def _send_web_widget(_channel: Channel, _identifier: str, _text: str) -> dict:
    """
    Web widget replies are pushed via WebSocket -- no outbound HTTP needed.
    """
    return {"status": "delivered_via_ws"}


def _post_json(url: str, payload: dict, headers: dict | None = None) -> dict:
    """
    POST JSON to an external API.
    """
    data = json.dumps(payload).encode()
    req = Request(url, data=data, method="POST")
    req.add_header("Content-Type", "application/json")
    if headers:
        for k, v in headers.items():
            req.add_header(k, v)

    try:
        with urlopen(req, timeout=15) as resp:
            return json.loads(resp.read().decode())
    except Exception as exc:
        logger.error("Channel send failed: %s -- %s", url, exc)
        raise ChannelSendError(str(exc)) from exc
