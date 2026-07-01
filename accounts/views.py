from rest_framework import generics, permissions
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
    def get_queryset(self): return APIKey.objects.filter(user=self.request.user)