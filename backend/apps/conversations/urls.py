from django.urls import include, path
from rest_framework.routers import DefaultRouter

from .views import CannedResponseViewSet, ConversationViewSet

router = DefaultRouter()
router.register("conversations", ConversationViewSet)
router.register("canned-responses", CannedResponseViewSet)

urlpatterns = [
    path("", include(router.urls)),
]
