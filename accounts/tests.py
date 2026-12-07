from django.core.exceptions import ValidationError
from django.test import TestCase
from django.urls import reverse

from accounts.models import AppUser, Profile


class ProfileTests(TestCase):
    def test_profile_is_created_with_user(self):
        user = AppUser.objects.create_user('ivan', 'ivan@test.bg', 'Pass12345!')
        self.assertTrue(Profile.objects.filter(user=user).exists())

    def test_full_name_without_names_returns_username(self):
        user = AppUser.objects.create_user('ivan', 'ivan@test.bg', 'Pass12345!')
        self.assertEqual(user.profile.full_name(), 'ivan')

    def test_phone_with_letters_is_invalid(self):
        user = AppUser.objects.create_user('ivan', 'ivan@test.bg', 'Pass12345!')
        user.profile.phone = '0888abc'
        with self.assertRaises(ValidationError):
            user.profile.full_clean()


class RegisterTests(TestCase):
    def test_register_creates_user_and_logs_in(self):
        response = self.client.post(reverse('register'), {
            'username': 'petar',
            'email': 'petar@test.bg',
            'password1': 'StrongPass123!',
            'password2': 'StrongPass123!',
        })
        self.assertRedirects(response, reverse('home'))
        self.assertTrue(AppUser.objects.filter(username='petar').exists())
        self.assertIn('_auth_user_id', self.client.session)
