from rest_framework import viewsets
from rest_framework.permissions import IsAuthenticated

from .models import Account, AccountMembership
from .permissions import IsAdminUser
from .serializers import AccountMembershipSerializer, AccountSerializer


class AccountViewSet(viewsets.ModelViewSet):
    serializer_class = AccountSerializer
    permission_classes = [IsAuthenticated, IsAdminUser]
    search_fields = ["name", "domain"]
    ordering_fields = ["name", "created_at"]

    def get_queryset(self):
        """Non-superusers can only see accounts they belong to."""
        if self.request.user.is_superuser:
            return Account.objects.all()
        return Account.objects.filter(
            memberships__user=self.request.user,
        ).distinct()


class AccountMembershipViewSet(viewsets.ModelViewSet):
    queryset = AccountMembership.objects.select_related("user", "account").all()
    serializer_class = AccountMembershipSerializer
    permission_classes = [IsAuthenticated, IsAdminUser]
    filterset_fields = ["account", "role"]
