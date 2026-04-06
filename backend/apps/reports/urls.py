from django.urls import path

from . import views

urlpatterns = [
    path("reports/overview/", views.overview, name="reports-overview"),
    path("reports/time-series/", views.time_series, name="reports-time-series"),
    path("reports/agents/", views.agent_metrics, name="reports-agents"),
]
