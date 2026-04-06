"""
Conversation summarization service -- generate AI summaries of conversations.
"""

import logging

from django.conf import settings

import litellm

from apps.conversations.models import Conversation, Message

from .embeddings import _get_litellm_kwargs

logger = logging.getLogger(__name__)

SUMMARY_PROMPT = """Você é um assistente que resume conversas de suporte ao cliente.
Gere um resumo conciso em português incluindo:
1. Assunto/problema principal
2. Status atual
3. Ações tomadas
4. Pendências (se houver)

Formato: parágrafo único de 3-5 frases."""


def summarize_conversation(conversation_id: int) -> str:
    """
    Generate a concise summary of the conversation using LLM.
    """
    try:
        conversation = Conversation.objects.select_related("contact", "assignee").get(
            pk=conversation_id
        )
    except Conversation.DoesNotExist:
        return ""

    messages = (
        Message.objects.filter(conversation=conversation)
        .order_by("created_at")[: settings.AI_MAX_CONTEXT_MESSAGES]
    )

    if not messages:
        return "Conversa sem mensagens."

    conversation_text = "\n".join(
        f"{'Cliente' if m.message_type == Message.MessageType.INCOMING else 'Agente'}: {m.content}"
        for m in messages
    )

    chat_messages = [
        {"role": "system", "content": SUMMARY_PROMPT},
        {
            "role": "user",
            "content": f"Resuma esta conversa:\n\n{conversation_text}",
        },
    ]

    response = litellm.completion(
        model=settings.AI_MODEL,
        messages=chat_messages,
        max_tokens=500,
        temperature=0.3,
        **_get_litellm_kwargs(),
    )

    return response.choices[0].message.content.strip()


def generate_label_suggestions(conversation_id: int) -> list[str]:
    """
    Suggest labels/tags for a conversation based on content analysis.
    """
    try:
        conversation = Conversation.objects.get(pk=conversation_id)
    except Conversation.DoesNotExist:
        return []

    messages = (
        Message.objects.filter(
            conversation=conversation,
            message_type=Message.MessageType.INCOMING,
        )
        .order_by("-created_at")[:5]
    )

    if not messages:
        return []

    content = " ".join(m.content for m in messages)

    chat_messages = [
        {
            "role": "system",
            "content": (
                "Analise a mensagem do cliente e sugira de 1 a 5 labels/tags "
                "relevantes para categorizar esta conversa. "
                "Retorne apenas as labels separadas por vírgula, sem explicações."
            ),
        },
        {"role": "user", "content": content[:2000]},
    ]

    response = litellm.completion(
        model=settings.AI_MODEL,
        messages=chat_messages,
        max_tokens=100,
        temperature=0.3,
        **_get_litellm_kwargs(),
    )

    raw = response.choices[0].message.content.strip()
    return [label.strip() for label in raw.split(",") if label.strip()]
