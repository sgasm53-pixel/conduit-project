from django.urls import path
from telemetry.views import StationListView, StationDetailView, StationCurrentTelemetryView

urlpatterns = [
    path('stations/', StationListView.as_view()),
    path('stations/<slug:slug>/', StationDetailView.as_view()),
    path('stations/<slug:slug>/current/', StationCurrentTelemetryView.as_view()),
]