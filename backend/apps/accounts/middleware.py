"""
Tenant middleware -- resolves the current account from the authenticated user
and attaches it to request.account for downstream use.
"""

from django.http import JsonResponse

from apps.accounts.models import AccountMembership


class TenantMiddleware:
    """
    Sets request.account based on:
    1. X-Account-Id header (when user belongs to multiple accounts)
    2. The user's first (and possibly only) account membership
    """

    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        request.account = None
        request.account_role = None

        if not hasattr(request, "user") or not request.user.is_authenticated:
            return self.get_response(request)

        account_id = request.headers.get("X-Account-Id")

        if account_id:
            membership = (
                AccountMembership.objects.filter(
                    user=request.user,
                    account_id=account_id,
                    account__is_active=True,
                )
                .select_related("account")
                .first()
            )
        else:
            membership = (
                AccountMembership.objects.filter(
                    user=request.user,
                    account__is_active=True,
                )
                .select_related("account")
                .first()
            )

        if membership:
            request.account = membership.account
            request.account_role = membership.role

        return self.get_response(request)
