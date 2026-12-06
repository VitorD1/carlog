from django.contrib.auth.mixins import LoginRequiredMixin
from django.db.models import Q
from django.urls import reverse_lazy
from django.views.generic import ListView, DetailView, CreateView, UpdateView, DeleteView

from cars.forms import CarForm, CarEditForm, CarSearchForm
from cars.models import Car
from common.mixins import is_mechanic


class CarListView(LoginRequiredMixin, ListView):
    template_name = 'cars/car_list.html'
    context_object_name = 'cars'

    def get_queryset(self):
        if is_mechanic(self.request.user):
            cars = Car.objects.select_related('owner')
        else:
            cars = Car.objects.filter(owner=self.request.user)

        query = self.request.GET.get('query')
        if query:
            cars = cars.filter(Q(plate__icontains=query) | Q(make__icontains=query))
        return cars

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['form'] = CarSearchForm(self.request.GET)
        return context


class CarDetailView(LoginRequiredMixin, DetailView):
    template_name = 'cars/car_detail.html'
    context_object_name = 'car'

    def get_queryset(self):
        if is_mechanic(self.request.user):
            return Car.objects.all()
        return Car.objects.filter(owner=self.request.user)


class OwnerCarMixin(LoginRequiredMixin):
    def get_queryset(self):
        return Car.objects.filter(owner=self.request.user)


class CarCreateView(LoginRequiredMixin, CreateView):
    form_class = CarForm
    template_name = 'cars/car_form.html'

    def form_valid(self, form):
        form.instance.owner = self.request.user
        return super().form_valid(form)

    def get_success_url(self):
        return reverse_lazy('car-detail', kwargs={'pk': self.object.pk})


class CarEditView(OwnerCarMixin, UpdateView):
    form_class = CarEditForm
    template_name = 'cars/car_form.html'

    def get_success_url(self):
        return reverse_lazy('car-detail', kwargs={'pk': self.object.pk})


class CarDeleteView(OwnerCarMixin, DeleteView):
    template_name = 'cars/car_delete.html'
    success_url = reverse_lazy('car-list')
