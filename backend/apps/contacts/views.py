from rest_framework import status, viewsets
from rest_framework.decorators import action
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response

from apps.accounts.mixins import AccountViewSetMixin

from .filters import ContactFilter
from .models import Contact, ContactLabel, ContactNote, Label
from .serializers import (
    ContactLabelSerializer,
    ContactListSerializer,
    ContactNoteSerializer,
    ContactSerializer,
    LabelSerializer,
)


class ContactViewSet(AccountViewSetMixin, viewsets.ModelViewSet):
    queryset = Contact.objects.all()
    permission_classes = [IsAuthenticated]
    filterset_class = ContactFilter
    search_fields = ["name", "email", "phone", "identifier"]
    ordering_fields = ["name", "created_at", "last_activity_at"]

    def get_serializer_class(self):
        if self.action == "list":
            return ContactListSerializer
        return ContactSerializer

    @action(detail=True, methods=["get", "post"])
    def notes(self, request, pk=None):
        contact = self.get_object()
        if request.method == "POST":
            serializer = ContactNoteSerializer(data={**request.data, "contact": contact.pk})
            serializer.is_valid(raise_exception=True)
            serializer.save(user=request.user)
            return Response(serializer.data, status=status.HTTP_201_CREATED)

        notes = ContactNote.objects.filter(contact=contact).select_related("user")
        serializer = ContactNoteSerializer(notes, many=True)
        return Response(serializer.data)

    @action(detail=True, methods=["post"], url_path="add-label")
    def add_label(self, request, pk=None):
        contact = self.get_object()
        label_id = request.data.get("label_id")
        if not label_id:
            return Response(
                {"detail": "label_id is required."},
                status=status.HTTP_400_BAD_REQUEST,
            )
        try:
            label = Label.objects.get(pk=label_id)
        except Label.DoesNotExist:
            return Response(
                {"detail": "Label not found."},
                status=status.HTTP_404_NOT_FOUND,
            )
        cl, created = ContactLabel.objects.get_or_create(contact=contact, label=label)
        if not created:
            return Response(
                {"detail": "Label already assigned."},
                status=status.HTTP_409_CONFLICT,
            )
        return Response(ContactLabelSerializer(cl).data, status=status.HTTP_201_CREATED)


class LabelViewSet(AccountViewSetMixin, viewsets.ModelViewSet):
    queryset = Label.objects.all()
    serializer_class = LabelSerializer
    permission_classes = [IsAuthenticated]
    search_fields = ["title"]
