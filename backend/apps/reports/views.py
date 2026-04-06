from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response

from . import services


def _get_account(request):
    """Return account or raise 400 if tenant context is missing."""
    account = getattr(request, "account", None)
    if account is None:
        return None
    return account


@api_view(["GET"])
@permission_classes([IsAuthenticated])
def overview(request):
    """
    GET /api/v1/reports/overview/?days=7
    Returns aggregated overview metrics for the current account.
    """
    account = _get_account(request)
    if account is None:
        return Response({"detail": "Account context required."}, status=400)
    days = int(request.query_params.get("days", 7))
    data = services.get_overview(days=days, account=account)
    return Response(data)


@api_view(["GET"])
@permission_classes([IsAuthenticated])
def time_series(request):
    """
    GET /api/v1/reports/time-series/?metric=conversations_count&days=30
    Returns daily data points for a metric, scoped to the current account.
    """
    account = _get_account(request)
    if account is None:
        return Response({"detail": "Account context required."}, status=400)
    metric_type = request.query_params.get("metric", "conversations_count")
    days = int(request.query_params.get("days", 30))
    data = services.get_time_series(
        metric_type=metric_type, days=days, account=account,
    )
    return Response(data)


@api_view(["GET"])
@permission_classes([IsAuthenticated])
def agent_metrics(request):
    """
    GET /api/v1/reports/agents/?days=7
    Returns per-agent performance metrics, scoped to the current account.
    """
    account = _get_account(request)
    if account is None:
        return Response({"detail": "Account context required."}, status=400)
    days = int(request.query_params.get("days", 7))
    data = services.get_agent_metrics(days=days, account=account)
    return Response(data)
