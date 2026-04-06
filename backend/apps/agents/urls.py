from django.urls import include, path
from rest_framework.routers import DefaultRouter

from .views import TeamViewSet, UserViewSet

router = DefaultRouter()
router.register("agents", UserViewSet)
router.register("teams", TeamViewSet)

urlpatterns = [
    path("", include(router.urls)),
]
