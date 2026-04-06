from rest_framework import viewsets
from rest_framework.decorators import action
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response

from apps.accounts.mixins import AccountViewSetMixin

from .models import AutomationRule
from .serializers import AutomationRuleListSerializer, AutomationRuleSerializer


class AutomationRuleViewSet(AccountViewSetMixin, viewsets.ModelViewSet):
    """
    CRUD for automation rules with nested conditions/actions. Scoped to current account.
    """

    queryset = AutomationRule.objects.prefetch_related("conditions", "actions")
    permission_classes = [IsAuthenticated]

    def get_serializer_class(self):
        if self.action == "list":
            return AutomationRuleListSerializer
        return AutomationRuleSerializer

    @action(detail=True, methods=["post"])
    def toggle(self, request, pk=None):
        """Toggle rule active/inactive."""
        rule = self.get_object()
        rule.is_active = not rule.is_active
        rule.save(update_fields=["is_active"])
        return Response({"id": rule.pk, "is_active": rule.is_active})
