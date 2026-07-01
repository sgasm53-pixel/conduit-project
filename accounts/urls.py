from django.urls import path
from rest_framework_simplejwt.views import TokenObtainPairView, TokenRefreshView
from accounts.views import SignupView, UserProfileView, APIKeyListView, APIKeyRevokeView

urlpatterns = [
    path('auth/signup/', SignupView.as_view()),
    path('auth/login/', TokenObtainPairView.as_view()),
    path('auth/refresh/', TokenRefreshView.as_view()),
    path('auth/me/', UserProfileView.as_view()),
    path('auth/api-keys/', APIKeyListView.as_view()),
    path('auth/api-keys/<uuid:pk>/', APIKeyRevokeView.as_view()),
]