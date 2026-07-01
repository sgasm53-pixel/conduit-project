from rest_framework import serializers
from telemetry.models import WeatherStation, WeatherMeasurement, WeatherAlert

class WeatherStationSerializer(serializers.ModelSerializer):
    class Meta:
        model = WeatherStation
        fields = '__all__'

class WeatherMeasurementSerializer(serializers.ModelSerializer):
    class Meta:
        model = WeatherMeasurement
        fields = '__all__'

class WeatherAlertSerializer(serializers.ModelSerializer):
    class Meta:
        model = WeatherAlert
        fields = '__all__'