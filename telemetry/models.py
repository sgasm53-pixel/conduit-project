from django.db import models

class WeatherStation(models.Model):
    name = models.CharField(max_length=255)
    instrument_name = models.CharField(max_length=255)
    status = models.CharField(max_length=50, default='active')
    slug = models.SlugField(unique=True)

class WeatherMeasurement(models.Model):
    station = models.ForeignKey(WeatherStation, on_delete=models.CASCADE, related_name='measurements')
    timestamp = models.DateTimeField()
    battery_voltage = models.FloatField(null=True, blank=True)
    cell_signal = models.FloatField(null=True, blank=True)
    bmx_temperature = models.FloatField(null=True, blank=True)
    mcp_temperature = models.FloatField(null=True, blank=True)
    sht_temperature = models.FloatField(null=True, blank=True)
    sht_humidity = models.FloatField(null=True, blank=True)
    wind_speed = models.FloatField(null=True, blank=True)
    wind_direction = models.FloatField(null=True, blank=True)
    rain_gauge_1 = models.FloatField(null=True, blank=True)
    rain_gauge_2 = models.FloatField(null=True, blank=True)
    light_visible = models.FloatField(null=True, blank=True)
    light_uv = models.FloatField(null=True, blank=True)
    wbgt = models.FloatField(null=True, blank=True)
    heat_index = models.FloatField(null=True, blank=True)

    class Meta:
        ordering = ['-timestamp']

class WeatherAlert(models.Model):
    station = models.ForeignKey(WeatherStation, on_delete=models.CASCADE, related_name='alerts')
    measurement = models.ForeignKey(WeatherMeasurement, on_delete=models.CASCADE, related_name='alerts')
    severity = models.CharField(max_length=20)
    message = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)