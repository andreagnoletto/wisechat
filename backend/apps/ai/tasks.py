"""
Celery tasks for async AI operations.
"""

import logging

from celery import shared_task

from .services.embeddings import store_embedding
from .services.summary import summarize_conversation

logger = logging.getLogger(__name__)


@shared_task(name="ai.embed_message", queue="ai")
def embed_message_task(message_id: int):
    """
    Generate and store embedding for a message.
    """
    from apps.conversations.models import Message

    try:
        message = Message.objects.get(pk=message_id)
        if message.content:
            store_embedding("message", message.pk, message.content)
    except Message.DoesNotExist:
        logger.warning("Message %d not found for embedding", message_id)
    except Exception:
        logger.exception("Failed to embed message %d", message_id)


@shared_task(name="ai.embed_canned_response", queue="ai")
def embed_canned_response_task(canned_response_id: int):
    """
    Generate and store embedding for a canned response.
    """
    from apps.conversations.models import CannedResponse

    try:
        cr = CannedResponse.objects.get(pk=canned_response_id)
        content = f"{cr.short_code}: {cr.content}"
        store_embedding("canned_response", cr.pk, content)
    except CannedResponse.DoesNotExist:
        logger.warning("CannedResponse %d not found for embedding", canned_response_id)
    except Exception:
        logger.exception("Failed to embed canned response %d", canned_response_id)


@shared_task(name="ai.embed_knowledge_article", queue="ai")
def embed_knowledge_article_task(article_id: int):
    """
    Generate and store embedding for a knowledge base article.
    """
    from .models import KnowledgeArticle

    try:
        article = KnowledgeArticle.objects.get(pk=article_id)
        content = f"{article.title}\n\n{article.content}"
        store_embedding("knowledge_base", article.pk, content)
    except KnowledgeArticle.DoesNotExist:
        logger.warning("KnowledgeArticle %d not found for embedding", article_id)
    except Exception:
        logger.exception("Failed to embed knowledge article %d", article_id)


@shared_task(name="ai.summarize_conversation", queue="ai")
def summarize_conversation_task(conversation_id: int) -> str:
    """
    Generate a summary for a conversation (async).
    """
    try:
        return summarize_conversation(conversation_id)
    except Exception:
        logger.exception("Failed to summarize conversation %d", conversation_id)
        return ""
