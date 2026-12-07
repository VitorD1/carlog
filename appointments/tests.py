from datetime import date, timedelta

from django.contrib.auth.models import Group
from django.test import TestCase
from django.urls import reverse

from accounts.models import AppUser
from appointments.forms import AppointmentForm
from appointments.models import Appointment
from cars.models import Car


class AppointmentTests(TestCase):
    def setUp(self):
        self.owner = AppUser.objects.create_user('ivan', 'ivan@test.bg', 'Pass12345!')
        self.mechanic = AppUser.objects.create_user('mech', 'mech@test.bg', 'Pass12345!')
        self.mechanic.groups.add(Group.objects.get(name='Mechanics'))
        self.car = Car.objects.create(owner=self.owner, plate='CA1234AB', make='Opel', model='Astra', year=2015, mileage=150000)
        self.appointment = Appointment.objects.create(car=self.car, preferred_date=date.today() + timedelta(days=3), problem='Смяна на масло')

    def test_past_date_is_rejected(self):
        form = AppointmentForm(self.owner, data={'car': self.car.pk, 'preferred_date': date.today() - timedelta(days=1), 'problem': 'Тест'})
        self.assertFalse(form.is_valid())
        self.assertIn('preferred_date', form.errors)

    def test_client_cannot_change_status(self):
        self.client.login(username='ivan', password='Pass12345!')
        response = self.client.post(reverse('appointment-status', kwargs={'pk': self.appointment.pk, 'status': 'accepted'}))
        self.assertEqual(response.status_code, 403)

    def test_mechanic_accepts_appointment(self):
        self.client.login(username='mech', password='Pass12345!')
        self.client.post(reverse('appointment-status', kwargs={'pk': self.appointment.pk, 'status': 'accepted'}))
        self.appointment.refresh_from_db()
        self.assertEqual(self.appointment.status, Appointment.Status.ACCEPTED)
        self.assertEqual(self.appointment.mechanic, self.mechanic)
