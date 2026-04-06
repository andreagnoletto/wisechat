"""
AI models -- embeddings store and configuration.
"""

from django.db import models
from pgvector.django import VectorField


class Embedding(models.Model):
    """
    Vector embedding for a message or knowledge-base article.
    Uses pgvector for efficient similarity search.
    Scoped to an account.
    """

    account = models.ForeignKey(
        "accounts.Account",
        on_delete=models.CASCADE,
        related_name="embeddings",
    )

    class ContentSource(models.TextChoices):
        MESSAGE = "message", "Message"
        CANNED_RESPONSE = "canned_response", "Canned Response"
        KNOWLEDGE_BASE = "knowledge_base", "Knowledge Base"

    source_type = models.CharField(
        max_length=20,
        choices=ContentSource.choices,
        db_index=True,
    )
    source_id = models.IntegerField(
        help_text="PK of the source object (message, canned_response, etc.)",
    )
    content = models.TextField(
        help_text="Original text that was embedded",
    )
    embedding = VectorField(
        dimensions=1536,
        help_text="Vector embedding from the AI model",
    )

    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at"]
        indexes = [
            models.Index(fields=["source_type", "source_id"]),
        ]

    def __str__(self):
        return f"Embedding({self.source_type}:{self.source_id})"


class KnowledgeArticle(models.Model):
    """
    Knowledge base article for AI-powered reply suggestions.
    Scoped to an account.
    """

    account = models.ForeignKey(
        "accounts.Account",
        on_delete=models.CASCADE,
        related_name="knowledge_articles",
    )

    title = models.CharField(max_length=500)
    content = models.TextField()
    category = models.CharField(max_length=100, blank=True, default="")
    is_active = models.BooleanField(default=True)

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["-updated_at"]

    def __str__(self):
        return self.title
