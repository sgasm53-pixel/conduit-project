from django.db.models.signals import post_save
from django.dispatch import receiver
from telemetry.models import WeatherMeasurement, WeatherAlert
from telemetry.severity import determine_alert_severity

@receiver(post_save, sender=WeatherMeasurement)
def generate_measurement_alert(sender, instance, created, **kwargs):
    if created:
        severity, message = determine_alert_severity(instance.wbgt, instance.heat_index)
        WeatherAlert.objects.create(station=instance.station, measurement=instance, severity=severity, message=message)