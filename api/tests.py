from django.test import TestCase

from accounts.models import AppUser
from cars.models import Car


class ApiTests(TestCase):
    def setUp(self):
        self.owner = AppUser.objects.create_user('ivan', 'ivan@test.bg', 'Pass12345!')
        self.other = AppUser.objects.create_user('petar', 'petar@test.bg', 'Pass12345!')
        self.car = Car.objects.create(owner=self.owner, plate='CA1234AB', make='Opel', model='Astra', year=2015, mileage=150000)

    def test_operations_are_public(self):
        response = self.client.get('/api/operations/')
        self.assertEqual(response.status_code, 200)
        self.assertEqual(len(response.json()), 19)

    def test_cars_require_login(self):
        response = self.client.get('/api/cars/')
        self.assertEqual(response.status_code, 403)

    def test_create_car_sets_owner(self):
        self.client.login(username='petar', password='Pass12345!')
        response = self.client.post('/api/cars/', {'plate': 'PB1111AA', 'make': 'VW', 'model': 'Golf', 'year': 2010, 'mileage': 200000})
        self.assertEqual(response.status_code, 201)
        self.assertEqual(Car.objects.get(plate='PB1111AA').owner, self.other)

    def test_other_user_cannot_see_car(self):
        self.client.login(username='petar', password='Pass12345!')
        response = self.client.get(f'/api/cars/{self.car.pk}/')
        self.assertEqual(response.status_code, 403)
