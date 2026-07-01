from django.utils import timezone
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
        return (api_key.user, api_key)