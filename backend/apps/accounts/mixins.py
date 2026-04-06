"""
Multi-tenancy mixins for models and viewsets.
"""

from django.db import models


class AccountMixin(models.Model):
    """
    Abstract model mixin that adds an account FK.
    All tenant-scoped models should inherit from this.
    """

    account = models.ForeignKey(
        "accounts.Account",
        on_delete=models.CASCADE,
        related_name="%(app_label)s_%(class)ss",
    )

    class Meta:
        abstract = True


class AccountViewSetMixin:
    """
    ViewSet mixin that auto-filters querysets by the current account
    and sets account on create.

    Also resolves request.account at the DRF level (after JWT auth)
    if the TenantMiddleware didn't set it (e.g. for token-based requests).
    """

    def _resolve_account(self):
        """Ensure request.account is set, resolving from X-Account-Id if needed."""
        if hasattr(self.request, "account") and self.request.account:
            return self.request.account

        if not hasattr(self.request, "user") or not self.request.user.is_authenticated:
            return None

        from apps.accounts.models import AccountMembership

        account_id = self.request.headers.get("X-Account-Id")
        if account_id:
            membership = (
                AccountMembership.objects.filter(
                    user=self.request.user,
                    account_id=account_id,
                    account__is_active=True,
                )
                .select_related("account")
                .first()
            )
        else:
            membership = (
                AccountMembership.objects.filter(
                    user=self.request.user,
                    account__is_active=True,
                )
                .select_related("account")
                .first()
            )

        if membership:
            self.request.account = membership.account
            self.request.account_role = membership.role
            return membership.account

        return None

    def get_queryset(self):
        qs = super().get_queryset()
        account = self._resolve_account()
        if account:
            return qs.filter(account=account)
        return qs.none()

    def perform_create(self, serializer):
        account = self._resolve_account()
        if account:
            serializer.save(account=account)
        else:
            serializer.save()
