from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from .models import User

# This tells Django to display your custom User model on the dashboard
admin.site.register(User, UserAdmin)