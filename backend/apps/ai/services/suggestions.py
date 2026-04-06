"""
Reply suggestion service -- suggest replies based on conversation context.
Uses LiteLLM for LLM completion + embeddings for knowledge retrieval.
"""

import logging

from django.conf import settings

import litellm

from apps.conversations.models import Conversation, Message

from .embeddings import _get_litellm_kwargs, search_similar

logger = logging.getLogger(__name__)

SYSTEM_PROMPT = """Você é um assistente de suporte ao cliente. Com base no contexto da conversa
e nos artigos de conhecimento fornecidos, sugira respostas úteis e profissionais em português.
Forneça exatamente 3 sugestões de resposta, separadas por '---'.
Cada sugestão deve ser concisa (máximo 2 parágrafos) e diretamente relevante à pergunta do cliente."""


def get_reply_suggestions(conversation_id: int, num_suggestions: int = 3) -> list[str]:
    """
    Generate AI-powered reply suggestions for a conversation.
    """
    try:
        conversation = Conversation.objects.select_related("contact").get(pk=conversation_id)
    except Conversation.DoesNotExist:
        return []

    # Build conversation context
    messages = (
        Message.objects.filter(conversation=conversation)
        .order_by("-created_at")[: settings.AI_MAX_CONTEXT_MESSAGES]
    )
    messages = list(reversed(messages))

    if not messages:
        return []

    # Get the last customer message for knowledge search
    last_incoming = next(
        (m for m in reversed(messages) if m.message_type == Message.MessageType.INCOMING),
        None,
    )

    # Search knowledge base for relevant context
    knowledge_context = ""
    if last_incoming:
        similar = search_similar(
            query=last_incoming.content,
            source_type="knowledge_base",
            limit=3,
        )
        if similar:
            articles = "\n\n".join(
                f"[Artigo] {emb.content[:500]}" for emb in similar
            )
            knowledge_context = f"\n\nArtigos relevantes da base de conhecimento:\n{articles}"

    # Build chat messages for LLM
    chat_messages = [{"role": "system", "content": SYSTEM_PROMPT}]

    conversation_text = "\n".join(
        f"{'Cliente' if m.message_type == Message.MessageType.INCOMING else 'Agente'}: {m.content}"
        for m in messages
    )

    user_prompt = f"""Conversa com {conversation.contact.name}:

{conversation_text}
{knowledge_context}

Sugira {num_suggestions} respostas profissionais para o agente enviar:"""

    chat_messages.append({"role": "user", "content": user_prompt})

    response = litellm.completion(
        model=settings.AI_MODEL,
        messages=chat_messages,
        max_tokens=1000,
        temperature=0.7,
        **_get_litellm_kwargs(),
    )

    raw_text = response.choices[0].message.content.strip()

    # Split by separator
    suggestions = [s.strip() for s in raw_text.split("---") if s.strip()]
    return suggestions[:num_suggestions]
