from django.contrib import admin

from .models import Embedding, KnowledgeArticle


@admin.register(KnowledgeArticle)
class KnowledgeArticleAdmin(admin.ModelAdmin):
    list_display = ("title", "category", "is_active", "updated_at")
    list_filter = ("is_active", "category")
    search_fields = ("title", "content")


@admin.register(Embedding)
class EmbeddingAdmin(admin.ModelAdmin):
    list_display = ("source_type", "source_id", "created_at")
    list_filter = ("source_type",)
    readonly_fields = ("embedding",)
