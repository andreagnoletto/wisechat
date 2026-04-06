from rest_framework import viewsets
from rest_framework.permissions import IsAuthenticated

from apps.accounts.mixins import AccountViewSetMixin

from .models import Channel
from .serializers import ChannelListSerializer, ChannelSerializer


class ChannelViewSet(AccountViewSetMixin, viewsets.ModelViewSet):
    """
    CRUD for channels / inboxes. Scoped to current account.
    """

    queryset = Channel.objects.all()
    permission_classes = [IsAuthenticated]

    def get_serializer_class(self):
        if self.action == "list":
            return ChannelListSerializer
        return ChannelSerializer

    def get_queryset(self):
        qs = super().get_queryset()
        channel_type = self.request.query_params.get("channel_type")
        if channel_type:
            qs = qs.filter(channel_type=channel_type)
        return qs
