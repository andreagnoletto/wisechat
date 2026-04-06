from rest_framework import serializers

from .models import KnowledgeArticle


class KnowledgeArticleSerializer(serializers.ModelSerializer):
    class Meta:
        model = KnowledgeArticle
        fields = ("id", "title", "content", "category", "is_active", "created_at", "updated_at")
        read_only_fields = ("created_at", "updated_at")


class SuggestionsRequestSerializer(serializers.Serializer):
    conversation_id = serializers.IntegerField()
    num_suggestions = serializers.IntegerField(default=3, min_value=1, max_value=5)


class SummaryRequestSerializer(serializers.Serializer):
    conversation_id = serializers.IntegerField()


class LabelSuggestionsRequestSerializer(serializers.Serializer):
    conversation_id = serializers.IntegerField()
