from rest_framework import serializers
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
        read_only_fields = ['key']