from django.contrib.auth.models import Group
from django.core import mail
from django.core.exceptions import ValidationError
from django.test import TestCase
from django.urls import reverse

from accounts.models import AppUser
from cars.models import Car
from catalog.models import Operation
from protocols.models import Protocol, ProtocolOperation, ProtocolPart, Recommendation
from protocols.tasks import remind_recommendations


class ProtocolTests(TestCase):
    def setUp(self):
        self.owner = AppUser.objects.create_user('ivan', 'ivan@test.bg', 'Pass12345!')
        self.mechanic = AppUser.objects.create_user('mech', 'mech@test.bg', 'Pass12345!')
        self.mechanic.groups.add(Group.objects.get(name='Mechanics'))
        self.car = Car.objects.create(owner=self.owner, plate='CA1234AB', make='Opel', model='Astra', year=2015, mileage=150000)
        self.oil = Operation.objects.get(code='3.1')
        self.protocol = Protocol.objects.create(car=self.car, mechanic=self.mechanic, mileage=150000)
        ProtocolOperation.objects.create(protocol=self.protocol, operation=self.oil, labor_price=30)
        ProtocolPart.objects.create(protocol=self.protocol, name='Маслен филтър', quantity=2, unit_price=10)

    def test_totals(self):
        self.assertEqual(self.protocol.labor_total(), 30)
        self.assertEqual(self.protocol.parts_total(), 20)
        self.assertEqual(self.protocol.total(), 50)

    def test_lower_mileage_is_invalid(self):
        protocol = Protocol(car=self.car, mechanic=self.mechanic, mileage=100000)
        with self.assertRaises(ValidationError):
            protocol.full_clean()

    def test_new_protocol_updates_car_closes_recommendation_and_sends_email(self):
        recommendation = Recommendation.objects.create(car=self.car, mechanic=self.mechanic, due_mileage=160000)
        recommendation.operations.add(self.oil)
        self.client.login(username='mech', password='Pass12345!')
        self.client.post(reverse('protocol-add', kwargs={'car_pk': self.car.pk}), {
            'selected_operations': [self.oil.pk],
            'date': '2026-12-07',
            'mileage': 158000,
        })
        self.car.refresh_from_db()
        recommendation.refresh_from_db()
        self.assertEqual(self.car.mileage, 158000)
        self.assertEqual(recommendation.status, Recommendation.Status.DONE)
        self.assertEqual(len(mail.outbox), 1)
        self.assertEqual(mail.outbox[0].to, ['ivan@test.bg'])

    def test_client_cannot_open_protocol_list(self):
        self.client.login(username='ivan', password='Pass12345!')
        response = self.client.get(reverse('protocol-list'))
        self.assertEqual(response.status_code, 403)

    def test_owner_can_download_pdf(self):
        self.client.login(username='ivan', password='Pass12345!')
        response = self.client.get(reverse('protocol-pdf', kwargs={'pk': self.protocol.pk}))
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response['Content-Type'], 'application/pdf')

    def test_other_client_cannot_download_pdf(self):
        AppUser.objects.create_user('petar', 'petar@test.bg', 'Pass12345!')
        self.client.login(username='petar', password='Pass12345!')
        response = self.client.get(reverse('protocol-pdf', kwargs={'pk': self.protocol.pk}))
        self.assertEqual(response.status_code, 404)


class RecommendationTests(TestCase):
    def setUp(self):
        self.owner = AppUser.objects.create_user('ivan', 'ivan@test.bg', 'Pass12345!')
        self.mechanic = AppUser.objects.create_user('mech', 'mech@test.bg', 'Pass12345!')
        self.car = Car.objects.create(owner=self.owner, plate='CA1234AB', make='Opel', model='Astra', year=2015, mileage=150000)

    def test_recommendation_without_due_is_invalid(self):
        recommendation = Recommendation(car=self.car, mechanic=self.mechanic)
        with self.assertRaises(ValidationError):
            recommendation.full_clean()

    def test_overdue_by_mileage(self):
        recommendation = Recommendation.objects.create(car=self.car, mechanic=self.mechanic, due_mileage=140000)
        self.assertTrue(recommendation.is_overdue())

    def test_reminder_is_sent_only_once(self):
        Recommendation.objects.create(car=self.car, mechanic=self.mechanic, due_mileage=140000)
        Recommendation.objects.create(car=self.car, mechanic=self.mechanic, due_mileage=200000)
        self.assertEqual(remind_recommendations(), 1)
        self.assertEqual(remind_recommendations(), 0)
        self.assertEqual(len(mail.outbox), 1)
