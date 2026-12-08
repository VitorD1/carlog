import tempfile
from io import BytesIO

from django.core.files.uploadedfile import SimpleUploadedFile
from django.test import TestCase
from django.urls import reverse
from PIL import Image

from accounts.models import AppUser
from cars.forms import CarForm
from cars.models import Car


class CarTests(TestCase):
    def setUp(self):
        self.owner = AppUser.objects.create_user('ivan', 'ivan@test.bg', 'Pass12345!')
        self.other = AppUser.objects.create_user('petar', 'petar@test.bg', 'Pass12345!')
        self.car = Car.objects.create(owner=self.owner, plate='CA1234AB', make='Opel', model='Astra', year=2015, mileage=150000)

    def test_car_list_requires_login(self):
        response = self.client.get(reverse('car-list'))
        self.assertEqual(response.status_code, 302)

    def test_client_sees_only_own_cars(self):
        Car.objects.create(owner=self.other, plate='PB1111AA', make='VW', model='Golf', year=2010, mileage=200000)
        self.client.login(username='ivan', password='Pass12345!')
        response = self.client.get(reverse('car-list'))
        self.assertContains(response, 'CA1234AB')
        self.assertNotContains(response, 'PB1111AA')

    def test_other_client_cannot_open_car(self):
        self.client.login(username='petar', password='Pass12345!')
        response = self.client.get(reverse('car-detail', kwargs={'pk': self.car.pk}))
        self.assertEqual(response.status_code, 404)

    def test_invalid_plate_is_rejected(self):
        form = CarForm(data={'plate': 'ca 1234', 'make': 'Opel', 'model': 'Astra', 'year': 2015, 'mileage': 1000})
        self.assertFalse(form.is_valid())
        self.assertIn('plate', form.errors)

    def test_new_car_gets_logged_user_as_owner(self):
        self.client.login(username='petar', password='Pass12345!')
        self.client.post(reverse('car-add'), {'plate': 'PB1111AA', 'make': 'VW', 'model': 'Golf', 'year': 2010, 'mileage': 200000})
        self.assertEqual(Car.objects.get(plate='PB1111AA').owner, self.other)


class CarPhotoTests(TestCase):
    def test_uploaded_photo_has_no_gps_data(self):
        owner = AppUser.objects.create_user('ivan', 'ivan@test.bg', 'Pass12345!')
        image = Image.new('RGB', (3000, 2000), 'red')
        exif = Image.Exif()
        exif[0x8825] = {2: (42.0, 41.0, 0.0), 4: (23.0, 19.0, 0.0)}
        buffer = BytesIO()
        image.save(buffer, format='JPEG', exif=exif)
        photo = SimpleUploadedFile('car.jpg', buffer.getvalue(), content_type='image/jpeg')

        self.client.login(username='ivan', password='Pass12345!')
        with self.settings(MEDIA_ROOT=tempfile.mkdtemp()):
            self.client.post(reverse('car-add'), {'plate': 'CA1234AB', 'make': 'Opel', 'model': 'Astra', 'year': 2015, 'mileage': 1000, 'photo': photo})
            saved = Image.open(Car.objects.get(owner=owner).photo.path)
            self.assertEqual(len(saved.getexif()), 0)
            self.assertLessEqual(max(saved.size), 1600)
