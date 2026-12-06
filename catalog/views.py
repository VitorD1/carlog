from django.views.generic import ListView

from accounts.models import Profile
from catalog.models import Category


class CatalogView(ListView):
    model = Category
    template_name = 'catalog/catalog.html'
    context_object_name = 'categories'

    def get_queryset(self):
        return Category.objects.prefetch_related('operations')


class MechanicListView(ListView):
    template_name = 'catalog/mechanics.html'
    context_object_name = 'mechanics'

    def get_queryset(self):
        return Profile.objects.filter(user__groups__name='Mechanics').prefetch_related('specialties')
