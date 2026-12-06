from django.contrib.auth.mixins import LoginRequiredMixin
from django.shortcuts import get_object_or_404, redirect
from django.urls import reverse_lazy
from django.views import View
from django.views.generic import ListView, CreateView, UpdateView, DeleteView

from appointments.forms import AppointmentForm
from appointments.models import Appointment
from common.mixins import is_mechanic, MechanicRequiredMixin


class AppointmentListView(LoginRequiredMixin, ListView):
    template_name = 'appointments/appointment_list.html'
    context_object_name = 'appointments'

    def get_queryset(self):
        appointments = Appointment.objects.select_related('car', 'car__owner', 'mechanic')
        if is_mechanic(self.request.user):
            return appointments
        return appointments.filter(car__owner=self.request.user)


class PendingOwnerMixin(LoginRequiredMixin):
    def get_queryset(self):
        return Appointment.objects.filter(car__owner=self.request.user, status=Appointment.Status.PENDING)


class AppointmentCreateView(LoginRequiredMixin, CreateView):
    form_class = AppointmentForm
    template_name = 'appointments/appointment_form.html'
    success_url = reverse_lazy('appointment-list')

    def get_form_kwargs(self):
        kwargs = super().get_form_kwargs()
        kwargs['user'] = self.request.user
        return kwargs


class AppointmentEditView(PendingOwnerMixin, UpdateView):
    form_class = AppointmentForm
    template_name = 'appointments/appointment_form.html'
    success_url = reverse_lazy('appointment-list')

    def get_form_kwargs(self):
        kwargs = super().get_form_kwargs()
        kwargs['user'] = self.request.user
        return kwargs


class AppointmentDeleteView(PendingOwnerMixin, DeleteView):
    template_name = 'appointments/appointment_delete.html'
    success_url = reverse_lazy('appointment-list')


class AppointmentStatusView(MechanicRequiredMixin, View):
    def post(self, request, pk, status):
        appointment = get_object_or_404(Appointment, pk=pk, status=Appointment.Status.PENDING)
        if status in [Appointment.Status.ACCEPTED, Appointment.Status.REJECTED]:
            appointment.status = status
            appointment.mechanic = request.user
            appointment.save()
        return redirect('appointment-list')
