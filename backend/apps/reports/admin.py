from django.contrib import admin

from .models import ReportMetric


@admin.register(ReportMetric)
class ReportMetricAdmin(admin.ModelAdmin):
    list_display = ("metric_type", "value", "date", "agent", "channel_type")
    list_filter = ("metric_type", "date", "channel_type")
    date_hierarchy = "date"
