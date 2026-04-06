from django.utils import timezone
from rest_framework import status, viewsets
from rest_framework.decorators import action
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response

from apps.accounts.mixins import AccountViewSetMixin

from .filters import ConversationFilter
from .models import CannedResponse, Conversation, ConversationLabel, Message
from .serializers import (
    CannedResponseSerializer,
    ConversationLabelSerializer,
    ConversationListSerializer,
    ConversationSerializer,
    MessageSerializer,
)


class ConversationViewSet(AccountViewSetMixin, viewsets.ModelViewSet):
    queryset = Conversation.objects.select_related(
        "contact", "assignee", "team",
    ).all()
    permission_classes = [IsAuthenticated]
    filterset_class = ConversationFilter
    search_fields = ["subject", "contact__name", "contact__email"]
    ordering_fields = ["created_at", "last_activity_at", "priority"]

    def get_serializer_class(self):
        if self.action == "list":
            return ConversationListSerializer
        return ConversationSerializer

    # ── Nested messages ──────────────────────────────────────────

    @action(detail=True, methods=["get", "post"])
    def messages(self, request, pk=None):
        conversation = self.get_object()
        if request.method == "POST":
            serializer = MessageSerializer(
                data={**request.data, "conversation": conversation.pk},
            )
            serializer.is_valid(raise_exception=True)
            serializer.save(sender=request.user)
            return Response(serializer.data, status=status.HTTP_201_CREATED)

        qs = conversation.messages.select_related("sender", "contact").all()
        page = self.paginate_queryset(qs)
        if page is not None:
            serializer = MessageSerializer(page, many=True)
            return self.get_paginated_response(serializer.data)
        serializer = MessageSerializer(qs, many=True)
        return Response(serializer.data)

    # ── Status transitions ───────────────────────────────────────

    @action(detail=True, methods=["post"])
    def resolve(self, request, pk=None):
        conversation = self.get_object()
        conversation.status = Conversation.Status.RESOLVED
        conversation.resolved_at = timezone.now()
        conversation.save(update_fields=["status", "resolved_at", "last_activity_at"])
        return Response(ConversationSerializer(conversation).data)

    @action(detail=True, methods=["post"])
    def reopen(self, request, pk=None):
        conversation = self.get_object()
        conversation.status = Conversation.Status.OPEN
        conversation.resolved_at = None
        conversation.save(update_fields=["status", "resolved_at", "last_activity_at"])
        return Response(ConversationSerializer(conversation).data)

    @action(detail=True, methods=["post"])
    def snooze(self, request, pk=None):
        until = request.data.get("snoozed_until")
        if not until:
            return Response(
                {"detail": "snoozed_until is required."},
                status=status.HTTP_400_BAD_REQUEST,
            )
        conversation = self.get_object()
        conversation.status = Conversation.Status.SNOOZED
        conversation.snoozed_until = until
        conversation.save(update_fields=["status", "snoozed_until", "last_activity_at"])
        return Response(ConversationSerializer(conversation).data)

    # ── Assignment ───────────────────────────────────────────────

    @action(detail=True, methods=["post"])
    def assign(self, request, pk=None):
        conversation = self.get_object()
        assignee_id = request.data.get("assignee_id")
        conversation.assignee_id = assignee_id
        conversation.save(update_fields=["assignee_id", "last_activity_at"])
        return Response(ConversationSerializer(conversation).data)

    # ── Labels ───────────────────────────────────────────────────

    @action(detail=True, methods=["post"], url_path="add-label")
    def add_label(self, request, pk=None):
        conversation = self.get_object()
        label_id = request.data.get("label_id")
        if not label_id:
            return Response(
                {"detail": "label_id is required."},
                status=status.HTTP_400_BAD_REQUEST,
            )
        cl, created = ConversationLabel.objects.get_or_create(
            conversation=conversation, label_id=label_id,
        )
        if not created:
            return Response(
                {"detail": "Label already assigned."},
                status=status.HTTP_409_CONFLICT,
            )
        return Response(
            ConversationLabelSerializer(cl).data, status=status.HTTP_201_CREATED,
        )


class CannedResponseViewSet(AccountViewSetMixin, viewsets.ModelViewSet):
    queryset = CannedResponse.objects.all()
    serializer_class = CannedResponseSerializer
    permission_classes = [IsAuthenticated]
    search_fields = ["short_code", "content"]
