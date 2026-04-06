"""
Report metric snapshots -- pre-aggregated daily data for dashboards.
"""

from django.conf import settings
from django.db import models


class ReportMetric(models.Model):
    """
    Daily aggregated metric snapshot for reporting.
    Scoped to an account.
    """

    account = models.ForeignKey(
        "accounts.Account",
        on_delete=models.CASCADE,
        related_name="report_metrics",
    )

    class MetricType(models.TextChoices):
        CONVERSATIONS_COUNT = "conversations_count", "Conversations Count"
        INCOMING_MESSAGES = "incoming_messages", "Incoming Messages"
        OUTGOING_MESSAGES = "outgoing_messages", "Outgoing Messages"
        FIRST_RESPONSE_TIME = "first_response_time", "Avg First Response Time (s)"
        RESOLUTION_TIME = "resolution_time", "Avg Resolution Time (s)"
        RESOLUTIONS_COUNT = "resolutions_count", "Resolutions Count"

    metric_type = models.CharField(max_length=30, choices=MetricType.choices, db_index=True)
    value = models.FloatField(default=0)
    date = models.DateField(db_index=True)

    # Optional dimensions for drill-down
    agent = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
    )
    channel_type = models.CharField(max_length=30, blank=True, default="")

    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-date"]
        indexes = [
            models.Index(fields=["metric_type", "date"]),
            models.Index(fields=["agent", "date"]),
        ]
        unique_together = [("account", "metric_type", "date", "agent", "channel_type")]

    def __str__(self):
        return f"{self.metric_type} = {self.value} ({self.date})"
