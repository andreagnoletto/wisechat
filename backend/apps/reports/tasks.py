"""
Celery tasks for report generation.
"""

from celery import shared_task

from .services import compute_daily_metrics


@shared_task(name="reports.compute_daily_metrics")
def compute_daily_metrics_task():
    """
    Compute all daily metrics. Scheduled via Celery Beat (daily at 01:00).
    """
    compute_daily_metrics()
