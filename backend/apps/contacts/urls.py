from django.urls import include, path
from rest_framework.routers import DefaultRouter

from .views import ContactViewSet, LabelViewSet

router = DefaultRouter()
router.register("contacts", ContactViewSet)
router.register("labels", LabelViewSet)

urlpatterns = [
    path("", include(router.urls)),
]
