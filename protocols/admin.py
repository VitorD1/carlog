from django.contrib import admin

from protocols.models import Protocol, ProtocolOperation, ProtocolPart, Recommendation


class ProtocolOperationInline(admin.TabularInline):
    model = ProtocolOperation
    extra = 1


class ProtocolPartInline(admin.TabularInline):
    model = ProtocolPart
    extra = 1


@admin.register(Protocol)
class ProtocolAdmin(admin.ModelAdmin):
    list_display = ['id', 'car', 'date', 'mileage', 'mechanic']
    list_filter = ['date']
    search_fields = ['car__plate']
    inlines = [ProtocolOperationInline, ProtocolPartInline]


@admin.register(Recommendation)
class RecommendationAdmin(admin.ModelAdmin):
    list_display = ['car', 'due_date', 'due_mileage', 'status', 'mechanic']
    list_filter = ['status']
    search_fields = ['car__plate']
