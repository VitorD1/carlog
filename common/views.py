from django.views.generic import TemplateView

from accounts.models import Profile
from catalog.models import Category, Operation
from protocols.models import Protocol


class HomeView(TemplateView):
    template_name = 'common/home.html'

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['categories'] = Category.objects.all()
        context['operations_count'] = Operation.objects.count()
        context['protocols_count'] = Protocol.objects.count()
        context['mechanics_count'] = Profile.objects.filter(user__groups__name='Mechanics').count()
        return context
