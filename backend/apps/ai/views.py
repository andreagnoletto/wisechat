from rest_framework import status, viewsets
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response

from apps.accounts.mixins import AccountViewSetMixin

from .models import KnowledgeArticle
from .serializers import (
    KnowledgeArticleSerializer,
    LabelSuggestionsRequestSerializer,
    SuggestionsRequestSerializer,
    SummaryRequestSerializer,
)
from .services.suggestions import get_reply_suggestions
from .services.summary import generate_label_suggestions, summarize_conversation
from .tasks import embed_knowledge_article_task


class KnowledgeArticleViewSet(AccountViewSetMixin, viewsets.ModelViewSet):
    """
    CRUD for knowledge base articles. Scoped to current account.
    Embeddings are generated async on save.
    """

    queryset = KnowledgeArticle.objects.all()
    serializer_class = KnowledgeArticleSerializer
    permission_classes = [IsAuthenticated]

    def perform_create(self, serializer):
        super().perform_create(serializer)
        embed_knowledge_article_task.delay(serializer.instance.pk)

    def perform_update(self, serializer):
        serializer.save()
        embed_knowledge_article_task.delay(serializer.instance.pk)


@api_view(["POST"])
@permission_classes([IsAuthenticated])
def reply_suggestions(request):
    """
    POST /api/v1/ai/suggestions/
    Body: {"conversation_id": 1, "num_suggestions": 3}
    Returns: {"suggestions": ["...", "...", "..."]}
    """
    serializer = SuggestionsRequestSerializer(data=request.data)
    serializer.is_valid(raise_exception=True)

    suggestions = get_reply_suggestions(
        conversation_id=serializer.validated_data["conversation_id"],
        num_suggestions=serializer.validated_data.get("num_suggestions", 3),
    )
    return Response({"suggestions": suggestions})


@api_view(["POST"])
@permission_classes([IsAuthenticated])
def conversation_summary(request):
    """
    POST /api/v1/ai/summary/
    Body: {"conversation_id": 1}
    Returns: {"summary": "..."}
    """
    serializer = SummaryRequestSerializer(data=request.data)
    serializer.is_valid(raise_exception=True)

    summary = summarize_conversation(
        conversation_id=serializer.validated_data["conversation_id"],
    )
    return Response({"summary": summary})


@api_view(["POST"])
@permission_classes([IsAuthenticated])
def label_suggestions(request):
    """
    POST /api/v1/ai/label-suggestions/
    Body: {"conversation_id": 1}
    Returns: {"labels": ["bug", "billing", ...]}
    """
    serializer = LabelSuggestionsRequestSerializer(data=request.data)
    serializer.is_valid(raise_exception=True)

    labels = generate_label_suggestions(
        conversation_id=serializer.validated_data["conversation_id"],
    )
    return Response({"labels": labels})
