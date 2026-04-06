"""
Report computation services -- aggregate metrics from raw data.
"""

from datetime import date, timedelta

from django.db.models import Avg, Count, F, Q
from django.utils import timezone

from apps.conversations.models import Conversation, Message

from .models import ReportMetric


def compute_daily_metrics(target_date: date | None = None, account=None):
    """
    Compute and store all metrics for a given date (default: yesterday).
    Idempotent -- uses update_or_create to avoid duplicates.
    If account is provided, computes only for that account. If None, computes for all accounts.
    """
    if target_date is None:
        target_date = (timezone.now() - timedelta(days=1)).date()

    start = timezone.make_aware(timezone.datetime.combine(target_date, timezone.datetime.min.time()))
    end = start + timedelta(days=1)

    from apps.accounts.models import Account

    if account:
        accounts = [account]
    else:
        accounts = Account.objects.filter(is_active=True)

    for acct in accounts:
        _compute_conversations_count(target_date, start, end, acct)
        _compute_messages_count(target_date, start, end, acct)
        _compute_first_response_time(target_date, start, end, acct)
        _compute_resolution_time(target_date, start, end, acct)
        _compute_resolutions_count(target_date, start, end, acct)


def _compute_conversations_count(target_date, start, end, account):
    count = Conversation.objects.filter(
        account=account, created_at__gte=start, created_at__lt=end,
    ).count()
    ReportMetric.objects.update_or_create(
        account=account,
        metric_type="conversations_count",
        date=target_date,
        agent=None,
        channel_type="",
        defaults={"value": count},
    )


def _compute_messages_count(target_date, start, end, account):
    qs = Message.objects.filter(
        conversation__account=account, created_at__gte=start, created_at__lt=end,
    )

    incoming = qs.filter(message_type=Message.MessageType.INCOMING).count()
    outgoing = qs.filter(message_type=Message.MessageType.OUTGOING).count()

    ReportMetric.objects.update_or_create(
        account=account,
        metric_type="incoming_messages",
        date=target_date,
        agent=None,
        channel_type="",
        defaults={"value": incoming},
    )
    ReportMetric.objects.update_or_create(
        account=account,
        metric_type="outgoing_messages",
        date=target_date,
        agent=None,
        channel_type="",
        defaults={"value": outgoing},
    )


def _compute_first_response_time(target_date, start, end, account):
    """
    Average time between conversation creation and first agent reply (seconds).
    """
    conversations = Conversation.objects.filter(
        account=account,
        created_at__gte=start,
        created_at__lt=end,
        first_reply_at__isnull=False,
    ).annotate(
        frt=F("first_reply_at") - F("created_at"),
    )

    if conversations.exists():
        avg_frt = conversations.aggregate(avg=Avg("frt"))["avg"]
        if avg_frt:
            value = avg_frt.total_seconds()
        else:
            value = 0
    else:
        value = 0

    ReportMetric.objects.update_or_create(
        account=account,
        metric_type="first_response_time",
        date=target_date,
        agent=None,
        channel_type="",
        defaults={"value": value},
    )


def _compute_resolution_time(target_date, start, end, account):
    """
    Average time between conversation creation and resolution (seconds).
    """
    conversations = Conversation.objects.filter(
        account=account,
        resolved_at__gte=start,
        resolved_at__lt=end,
    ).annotate(
        rt=F("resolved_at") - F("created_at"),
    )

    if conversations.exists():
        avg_rt = conversations.aggregate(avg=Avg("rt"))["avg"]
        if avg_rt:
            value = avg_rt.total_seconds()
        else:
            value = 0
    else:
        value = 0

    ReportMetric.objects.update_or_create(
        account=account,
        metric_type="resolution_time",
        date=target_date,
        agent=None,
        channel_type="",
        defaults={"value": value},
    )


def _compute_resolutions_count(target_date, start, end, account):
    count = Conversation.objects.filter(
        account=account,
        resolved_at__gte=start,
        resolved_at__lt=end,
    ).count()
    ReportMetric.objects.update_or_create(
        account=account,
        metric_type="resolutions_count",
        date=target_date,
        agent=None,
        channel_type="",
        defaults={"value": count},
    )


def get_overview(days: int = 7, account=None) -> dict:
    """
    Return overview metrics for the last N days.
    """
    today = timezone.now().date()
    since = today - timedelta(days=days)

    qs = ReportMetric.objects.filter(
        date__gte=since,
        agent=None,
        channel_type="",
    )
    if account:
        qs = qs.filter(account=account)

    metrics = qs.values("metric_type").annotate(
        total=Count("id"),
        avg_value=Avg("value"),
    )

    return {m["metric_type"]: m["avg_value"] or 0 for m in metrics}


def get_time_series(metric_type: str, days: int = 30, account=None) -> list[dict]:
    """
    Return daily time series for a specific metric.
    """
    today = timezone.now().date()
    since = today - timedelta(days=days)

    qs = ReportMetric.objects.filter(
        metric_type=metric_type,
        date__gte=since,
        agent=None,
        channel_type="",
    )
    if account:
        qs = qs.filter(account=account)

    return list(qs.order_by("date").values("date", "value"))


def get_agent_metrics(days: int = 7, account=None) -> list[dict]:
    """
    Return per-agent metrics for the last N days.
    """
    today = timezone.now().date()
    since = today - timedelta(days=days)

    qs = ReportMetric.objects.filter(
        date__gte=since,
        agent__isnull=False,
    )
    if account:
        qs = qs.filter(account=account)

    return list(
        qs.values("agent__id", "agent__first_name", "agent__last_name", "metric_type")
        .annotate(avg_value=Avg("value"))
        .order_by("agent__id")
    )
