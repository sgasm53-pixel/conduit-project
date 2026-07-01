from rest_framework import generics, response
from accounts.authentication import APIKeyAuthentication
from telemetry.models import WeatherStation, WeatherMeasurement, WeatherAlert
from telemetry.serializers import WeatherStationSerializer, WeatherMeasurementSerializer, WeatherAlertSerializer

class BaseTelemetryView:
    authentication_classes = [APIKeyAuthentication]

class StationListView(BaseTelemetryView, generics.ListAPIView):
    queryset = WeatherStation.objects.all()
    serializer_class = WeatherStationSerializer

class StationDetailView(BaseTelemetryView, generics.RetrieveAPIView):
    queryset = WeatherStation.objects.all()
    serializer_class = WeatherStationSerializer
    lookup_field = 'slug'

class StationCurrentTelemetryView(BaseTelemetryView, generics.GenericAPIView):
    def get(self, request, slug):
        latest = WeatherMeasurement.objects.filter(station__slug=slug).first()
        return response.Response(WeatherMeasurementSerializer(latest).data if latest else {})