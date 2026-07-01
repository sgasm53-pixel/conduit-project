import os

# Define the folder layout and file contents
project_structure = {
    "requirements.txt": """django>=6.0,<6.1
djangorestframework>=3.15,<3.16
djangorestframework-simplejwt>=5.3,<5.4
django-cors-headers>=4.3,<4.4""",

    "config/settings.py": """import os
from pathlib import Path
from datetime import timedelta

BASE_DIR = Path(__file__).resolve().parent.parent
SECRET_KEY = 'django-insecure-conduit-core-platform-key-jhub'
DEBUG = True
ALLOWED_HOSTS = ['*']

INSTALLED_APPS = [
    'django.contrib.admin',
    'django.contrib.auth',
    'django.contrib.contenttypes',
    'django.contrib.sessions',
    'django.contrib.messages',
    'django.contrib.staticfiles',
    'rest_framework',
    'rest_framework_simplejwt',
    'corsheaders',
    'accounts',
    'telemetry',
    'ingestion',
]

MIDDLEWARE = [
    'corsheaders.middleware.CorsMiddleware',
    'django.middleware.security.SecurityMiddleware',
    'django.contrib.sessions.middleware.SessionMiddleware',
    'django.middleware.common.CommonMiddleware',
    'django.middleware.csrf.CsrfViewMiddleware',
    'django.contrib.auth.middleware.AuthenticationMiddleware',
    'django.contrib.messages.middleware.MessageMiddleware',
    'django.middleware.clickjacking.XFrameOptionsMiddleware',
]

CORS_ALLOW_ALL_ORIGINS = True
ROOT_URLCONF = 'config.urls'
WSGI_APPLICATION = 'config.wsgi.application'

DATABASES = {
    'default': {
        'ENGINE': 'django.db.backends.sqlite3',
        'NAME': BASE_DIR / 'db.sqlite3',
    }
}

AUTH_USER_MODEL = 'accounts.User'

REST_FRAMEWORK = {
    'DEFAULT_AUTHENTICATION_CLASSES': (
        'rest_framework_simplejwt.authentication.JWTAuthentication',
    ),
}

SIMPLE_JWT = {
    'ACCESS_TOKEN_LIFETIME': timedelta(minutes=30),
    'REFRESH_TOKEN_LIFETIME': timedelta(days=7),
    'AUTH_HEADER_TYPES': ('Bearer',),
}

LANGUAGE_CODE = 'en-us'
TIME_ZONE = 'UTC'
USE_I18N = True
USE_TZ = True
STATIC_URL = 'static/'
DEFAULT_AUTO_FIELD = 'django.db.models.BigAutoField'""",

    "config/urls.py": """from django.contrib import admin
from django.urls import path, include

urlpatterns = [
    path('admin/', admin.site.urls),
    path('api/v1/', include('accounts.urls')),
    path('api/v1/', include('telemetry.urls')),
]""",

    "config/__init__.py": "",
    "config/wsgi.py": """import os
from django.core.wsgi import get_wsgi_application
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'config.settings')
application = get_wsgi_application()""",
    "config/asgi.py": """import os
from django.core.asgi import get_asgi_application
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'config.settings')
application = get_asgi_application()""",

    "manage.py": """#!/usr/bin/env python
import os
import sys

def main():
    os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'config.settings')
    try:
        from django.core.management import execute_from_command_line
    except ImportError as exc:
        raise ImportError("Couldn't import Django.") from exc
    execute_from_command_line(sys.argv)

if __name__ == '__main__':
    main()""",

    "accounts/__init__.py": "",
    "accounts/apps.py": """from django.apps import AppConfig
class AccountsConfig(AppConfig):
    default_auto_field = 'django.db.models.BigAutoField'
    name = 'accounts'""",
    
    "accounts/models.py": """import uuid
import secrets
from django.db import models
from django.contrib.auth.models import AbstractUser

class User(AbstractUser):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    email = models.EmailField(unique=True)
    REQUIRED_FIELDS = ['username']
    USERNAME_FIELD = 'email'

class APIKey(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='api_keys')
    name = models.CharField(max_length=255, default='default-key')
    key = models.CharField(max_length=64, unique=True, editable=False)
    requests_per_minute = models.IntegerField(default=60)
    daily_quota = models.IntegerField(default=10000)
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def save(self, *args, **kwargs):
        if not self.key:
            self.key = secrets.token_hex(32)
        super().save(*args, **kwargs)""",

    "accounts/authentication.py": """from django.utils import timezone
from datetime import timedelta
from rest_framework import authentication, exceptions
from accounts.models import APIKey

class APIKeyAuthentication(authentication.BaseAuthentication):
    def authenticate(self, request):
        key_string = request.headers.get('X-API-KEY')
        if not key_string:
            return None
        try:
            api_key = APIKey.objects.get(key=key_string, is_active=True)
        except APIKey.DoesNotExist:
            raise exceptions.AuthenticationFailed('Invalid API key')
        return (api_key.user, api_key)""",

    "accounts/serializers.py": """from rest_framework import serializers
from django.contrib.auth import get_user_model
from accounts.models import APIKey

User = get_user_model()

class UserSignupSerializer(serializers.ModelSerializer):
    password = serializers.CharField(write_only=True)
    class Meta:
        model = User
        fields = ['id', 'email', 'username', 'password']
    def create(self, validated_data):
        return User.objects.create_user(email=validated_data['email'], username=validated_data['username'], password=validated_data['password'])

class UserProfileSerializer(serializers.ModelSerializer):
    class Meta:
        model = User
        fields = ['id', 'email', 'username']

class APIKeySerializer(serializers.ModelSerializer):
    class Meta:
        model = APIKey
        fields = ['id', 'name', 'key', 'requests_per_minute', 'daily_quota', 'is_active', 'created_at']
        read_only_fields = ['key']""",

    "accounts/views.py": """from rest_framework import generics, permissions
from django.contrib.auth import get_user_model
from accounts.models import APIKey
from accounts.serializers import UserSignupSerializer, UserProfileSerializer, APIKeySerializer

User = get_user_model()

class SignupView(generics.CreateAPIView):
    queryset = User.objects.all()
    serializer_class = UserSignupSerializer
    permission_classes = [permissions.AllowAny]

class UserProfileView(generics.RetrieveAPIView):
    serializer_class = UserProfileSerializer
    permission_classes = [permissions.IsAuthenticated]
    def get_object(self): return self.request.user

class APIKeyListView(generics.ListCreateAPIView):
    serializer_class = APIKeySerializer
    permission_classes = [permissions.IsAuthenticated]
    def get_queryset(self): return APIKey.objects.filter(user=self.request.user)
    def perform_create(self, serializer): serializer.save(user=self.request.user)

class APIKeyRevokeView(generics.DestroyAPIView):
    permission_classes = [permissions.IsAuthenticated]
    def get_queryset(self): return APIKey.objects.filter(user=self.request.user)""",

    "accounts/urls.py": """from django.urls import path
from rest_framework_simplejwt.views import TokenObtainPairView, TokenRefreshView
from accounts.views import SignupView, UserProfileView, APIKeyListView, APIKeyRevokeView

urlpatterns = [
    path('auth/signup/', SignupView.as_view()),
    path('auth/login/', TokenObtainPairView.as_view()),
    path('auth/refresh/', TokenRefreshView.as_view()),
    path('auth/me/', UserProfileView.as_view()),
    path('auth/api-keys/', APIKeyListView.as_view()),
    path('auth/api-keys/<uuid:pk>/', APIKeyRevokeView.as_view()),
]""",

    "telemetry/__init__.py": "default_app_config = 'telemetry.apps.TelemetryConfig'",
    "telemetry/apps.py": """from django.apps import AppConfig
class TelemetryConfig(AppConfig):
    default_auto_field = 'django.db.models.BigAutoField'
    name = 'telemetry'
    def ready(self): import telemetry.signals""",

    "telemetry/models.py": """from django.db import models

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
    created_at = models.DateTimeField(auto_now_add=True)""",

    "telemetry/severity.py": """def determine_alert_severity(wbgt, heat_index):
    wbgt = wbgt or 0.0
    heat_index = heat_index or 0.0
    if wbgt >= 31.0 or heat_index >= 51.0: return 'extreme', 'CRITICAL: Severe heat stress boundary breached.'
    if wbgt >= 29.0 or heat_index >= 39.0: return 'danger', 'WARNING: High thermal comfort load detected.'
    if wbgt >= 27.0 or heat_index >= 32.0: return 'warning', 'CAUTION: Thermal indices elevated.'
    return 'info', 'Nominal conditions registered across telemetry loops.'""",

    "telemetry/signals.py": """from django.db.models.signals import post_save
from django.dispatch import receiver
from telemetry.models import WeatherMeasurement, WeatherAlert
from telemetry.severity import determine_alert_severity

@receiver(post_save, sender=WeatherMeasurement)
def generate_measurement_alert(sender, instance, created, **kwargs):
    if created:
        severity, message = determine_alert_severity(instance.wbgt, instance.heat_index)
        WeatherAlert.objects.create(station=instance.station, measurement=instance, severity=severity, message=message)""",

    "telemetry/serializers.py": """from rest_framework import serializers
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
        fields = '__all__'""",

    "telemetry/views.py": """from rest_framework import generics, response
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
        return response.Response(WeatherMeasurementSerializer(latest).data if latest else {})""",

    "telemetry/urls.py": """from django.urls import path
from telemetry.views import StationListView, StationDetailView, StationCurrentTelemetryView

urlpatterns = [
    path('stations/', StationListView.as_view()),
    path('stations/<slug:slug>/', StationDetailView.as_view()),
    path('stations/<slug:slug>/current/', StationCurrentTelemetryView.as_view()),
]""",

    "ingestion/__init__.py": "",
    "ingestion/apps.py": """from django.apps import AppConfig
class IngestionConfig(AppConfig):
    default_auto_field = 'django.db.models.BigAutoField'
    name = 'ingestion'"""
}

print("Creating project folders and code files dynamically...")
for filepath, content in project_structure.items():
    dirname = os.path.dirname(filepath)
    if dirname and not os.path.exists(dirname):
        os.makedirs(dirname)
    with open(filepath, "w", encoding="utf-8") as f:
        f.write(content.strip())
print("Success! Your full architectural footprint is generated.")