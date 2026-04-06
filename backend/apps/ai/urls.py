from django.urls import path
from rest_framework.routers import DefaultRouter

from . import views

router = DefaultRouter()
router.register(r"ai/knowledge", views.KnowledgeArticleViewSet, basename="knowledge")

urlpatterns = [
    path("ai/suggestions/", views.reply_suggestions, name="ai-suggestions"),
    path("ai/summary/", views.conversation_summary, name="ai-summary"),
    path("ai/label-suggestions/", views.label_suggestions, name="ai-label-suggestions"),
] + router.urls
