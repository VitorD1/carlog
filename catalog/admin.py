from django.contrib import admin

from catalog.models import Category, Operation


class OperationInline(admin.TabularInline):
    model = Operation
    extra = 0


@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    list_display = ['code', 'name']
    inlines = [OperationInline]


@admin.register(Operation)
class OperationAdmin(admin.ModelAdmin):
    list_display = ['code', 'name', 'category', 'labor_price']
    list_filter = ['category']
    search_fields = ['code', 'name']
