from django.conf import settings
from django.contrib.auth.mixins import LoginRequiredMixin
from django.http import HttpResponse
from django.shortcuts import get_object_or_404
from django.template.loader import render_to_string
from django.urls import reverse_lazy
from django.views import View
from django.views.generic import ListView, DetailView, CreateView, UpdateView, DeleteView
from xhtml2pdf import pisa
from xhtml2pdf.config.resources import default_policy

from appointments.models import Appointment
from cars.models import Car
from common.mixins import is_mechanic, MechanicRequiredMixin
from protocols.forms import ProtocolForm, ProtocolEditForm, PartForm, RecommendationForm, ProtocolSearchForm
from protocols.models import Protocol, ProtocolOperation, ProtocolPart, Recommendation
from protocols.tasks import send_protocol_email


def save_operations(protocol, operations):
    protocol.protocol_operations.all().delete()
    for operation in operations:
        ProtocolOperation.objects.create(protocol=protocol, operation=operation, labor_price=operation.labor_price)

    car = protocol.car
    if protocol.mileage > car.mileage:
        car.mileage = protocol.mileage
        car.save()

    car.recommendations.filter(
        status=Recommendation.Status.PENDING,
        operations__in=operations,
    ).update(status=Recommendation.Status.DONE)


class ProtocolListView(MechanicRequiredMixin, ListView):
    template_name = 'protocols/protocol_list.html'
    context_object_name = 'protocols'
    paginate_by = 10

    def get_queryset(self):
        protocols = Protocol.objects.filter(mechanic=self.request.user).select_related('car')
        query = self.request.GET.get('query')
        if query:
            protocols = protocols.filter(car__plate__icontains=query)

        sort = self.request.GET.get('sort')
        if sort in ['date', '-date', '-mileage']:
            protocols = protocols.order_by(sort)
        return protocols

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['form'] = ProtocolSearchForm(self.request.GET)
        return context


class VisibleProtocolMixin(LoginRequiredMixin):
    def get_queryset(self):
        if is_mechanic(self.request.user):
            return Protocol.objects.all()
        return Protocol.objects.filter(car__owner=self.request.user)


class ProtocolDetailView(VisibleProtocolMixin, DetailView):
    template_name = 'protocols/protocol_detail.html'
    context_object_name = 'protocol'


class ProtocolPdfView(VisibleProtocolMixin, View):
    def get(self, request, pk):
        protocol = get_object_or_404(self.get_queryset(), pk=pk)
        fonts = settings.BASE_DIR / 'static' / 'fonts'
        html = render_to_string('protocols/protocol_pdf.html', {
            'protocol': protocol,
            'font': (fonts / 'DejaVuSans.ttf').as_posix(),
            'font_bold': (fonts / 'DejaVuSans-Bold.ttf').as_posix(),
        })
        response = HttpResponse(content_type='application/pdf')
        response['Content-Disposition'] = f'inline; filename="protocol-{protocol.pk}.pdf"'
        pisa.CreatePDF(html, dest=response, resource_policy=default_policy(settings.BASE_DIR))
        return response


class ProtocolCreateView(MechanicRequiredMixin, CreateView):
    form_class = ProtocolForm
    template_name = 'protocols/protocol_form.html'

    def get_form_kwargs(self):
        kwargs = super().get_form_kwargs()
        self.car = get_object_or_404(Car, pk=self.kwargs['car_pk'])
        kwargs['instance'] = Protocol(car=self.car, mechanic=self.request.user)
        return kwargs

    def get_initial(self):
        return {'mileage': get_object_or_404(Car, pk=self.kwargs['car_pk']).mileage}

    def form_valid(self, form):
        appointment = self.car.appointments.filter(status=Appointment.Status.ACCEPTED).first()
        if appointment:
            form.instance.appointment = appointment
            appointment.status = Appointment.Status.DONE
            appointment.save()

        response = super().form_valid(form)
        save_operations(self.object, form.cleaned_data['selected_operations'])
        send_protocol_email.delay(self.object.pk)
        return response

    def get_success_url(self):
        return reverse_lazy('protocol-detail', kwargs={'pk': self.object.pk})


class OwnProtocolMixin(MechanicRequiredMixin):
    def get_queryset(self):
        return Protocol.objects.filter(mechanic=self.request.user)


class ProtocolEditView(OwnProtocolMixin, UpdateView):
    form_class = ProtocolEditForm
    template_name = 'protocols/protocol_form.html'

    def form_valid(self, form):
        response = super().form_valid(form)
        save_operations(self.object, form.cleaned_data['selected_operations'])
        return response

    def get_success_url(self):
        return reverse_lazy('protocol-detail', kwargs={'pk': self.object.pk})


class ProtocolDeleteView(OwnProtocolMixin, DeleteView):
    template_name = 'common/confirm_delete.html'
    success_url = reverse_lazy('protocol-list')


class PartCreateView(MechanicRequiredMixin, CreateView):
    form_class = PartForm
    template_name = 'protocols/part_form.html'

    def form_valid(self, form):
        form.instance.protocol = get_object_or_404(Protocol, pk=self.kwargs['protocol_pk'], mechanic=self.request.user)
        return super().form_valid(form)

    def get_success_url(self):
        return reverse_lazy('protocol-detail', kwargs={'pk': self.kwargs['protocol_pk']})


class PartDeleteView(MechanicRequiredMixin, DeleteView):
    template_name = 'common/confirm_delete.html'

    def get_queryset(self):
        return ProtocolPart.objects.filter(protocol__mechanic=self.request.user)

    def get_success_url(self):
        return reverse_lazy('protocol-detail', kwargs={'pk': self.object.protocol.pk})


class RecommendationCreateView(MechanicRequiredMixin, CreateView):
    form_class = RecommendationForm
    template_name = 'protocols/recommendation_form.html'

    def get_form_kwargs(self):
        kwargs = super().get_form_kwargs()
        car = get_object_or_404(Car, pk=self.kwargs['car_pk'])
        kwargs['instance'] = Recommendation(car=car, mechanic=self.request.user)
        return kwargs

    def get_success_url(self):
        return reverse_lazy('car-detail', kwargs={'pk': self.object.car.pk})


class OwnRecommendationMixin(MechanicRequiredMixin):
    def get_queryset(self):
        return Recommendation.objects.filter(mechanic=self.request.user)

    def get_success_url(self):
        return reverse_lazy('car-detail', kwargs={'pk': self.object.car.pk})


class RecommendationEditView(OwnRecommendationMixin, UpdateView):
    form_class = RecommendationForm
    template_name = 'protocols/recommendation_form.html'

    def form_valid(self, form):
        form.instance.reminded = False
        return super().form_valid(form)


class RecommendationDeleteView(OwnRecommendationMixin, DeleteView):
    template_name = 'common/confirm_delete.html'
