from django.contrib import admin

from cars.models import Car


@admin.register(Car)
class CarAdmin(admin.ModelAdmin):
    list_display = ['plate', 'make', 'model', 'year', 'owner', 'mileage']
    list_filter = ['make']
    search_fields = ['plate', 'make', 'model', 'owner__username']
