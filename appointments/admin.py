from django.contrib import admin

from appointments.models import Appointment


@admin.register(Appointment)
class AppointmentAdmin(admin.ModelAdmin):
    list_display = ['car', 'preferred_date', 'status', 'mechanic']
    list_filter = ['status', 'preferred_date']
    search_fields = ['car__plate']
