"""
Embedding service -- generate and store vector embeddings via LiteLLM.
"""

import logging

from django.conf import settings

import litellm
from pgvector.django import CosineDistance

from apps.ai.models import Embedding

logger = logging.getLogger(__name__)


def _get_litellm_kwargs() -> dict:
    kwargs = {}
    if settings.LITELLM_API_KEY:
        kwargs["api_key"] = settings.LITELLM_API_KEY
    if settings.LITELLM_API_BASE:
        kwargs["api_base"] = settings.LITELLM_API_BASE
    return kwargs


def generate_embedding(text: str) -> list[float]:
    """
    Generate an embedding vector for the given text.
    """
    response = litellm.embedding(
        model=settings.AI_EMBEDDING_MODEL,
        input=[text],
        **_get_litellm_kwargs(),
    )
    return response.data[0]["embedding"]


def store_embedding(
    source_type: str,
    source_id: int,
    content: str,
) -> Embedding:
    """
    Generate and persist an embedding for a content source.
    Updates if already exists for the same source.
    """
    vector = generate_embedding(content)

    embedding, _ = Embedding.objects.update_or_create(
        source_type=source_type,
        source_id=source_id,
        defaults={
            "content": content,
            "embedding": vector,
        },
    )
    return embedding


def search_similar(
    query: str,
    source_type: str | None = None,
    limit: int = 5,
    max_distance: float = 0.5,
) -> list[Embedding]:
    """
    Find the most similar embeddings to the query text.
    """
    query_vector = generate_embedding(query)

    qs = Embedding.objects.annotate(
        distance=CosineDistance("embedding", query_vector),
    ).filter(distance__lt=max_distance)

    if source_type:
        qs = qs.filter(source_type=source_type)

    return list(qs.order_by("distance")[:limit])
