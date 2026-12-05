from django.contrib import admin
from django.contrib.auth.admin import UserAdmin

from accounts.models import AppUser, Profile


@admin.register(AppUser)
class AppUserAdmin(UserAdmin):
    list_display = ['username', 'email', 'is_staff']


@admin.register(Profile)
class ProfileAdmin(admin.ModelAdmin):
    list_display = ['user', 'first_name', 'last_name', 'city']
    filter_horizontal = ['specialties']
    search_fields = ['user__username', 'city']
