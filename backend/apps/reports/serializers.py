from rest_framework import serializers

from .models import ReportMetric


class ReportMetricSerializer(serializers.ModelSerializer):
    class Meta:
        model = ReportMetric
        fields = ("id", "metric_type", "value", "date", "agent", "channel_type")


class OverviewSerializer(serializers.Serializer):
    conversations_count = serializers.FloatField(default=0)
    incoming_messages = serializers.FloatField(default=0)
    outgoing_messages = serializers.FloatField(default=0)
    first_response_time = serializers.FloatField(default=0)
    resolution_time = serializers.FloatField(default=0)
    resolutions_count = serializers.FloatField(default=0)


class TimeSeriesPointSerializer(serializers.Serializer):
    date = serializers.DateField()
    value = serializers.FloatField()
