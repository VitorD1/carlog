from django.contrib.auth.models import AbstractUser
from django.core.validators import RegexValidator
from django.db import models


class AppUser(AbstractUser):
    email = models.EmailField(
        unique=True,
        error_messages={'unique': 'Вече има потребител с този имейл.'},
    )

    def __str__(self):
        return self.username


class Profile(models.Model):
    user = models.OneToOneField(
        AppUser,
        on_delete=models.CASCADE,
        primary_key=True,
    )

    first_name = models.CharField(
        max_length=30,
        blank=True,
    )

    last_name = models.CharField(
        max_length=30,
        blank=True,
    )

    phone = models.CharField(
        max_length=15,
        blank=True,
        validators=[RegexValidator(r'^\+?\d{6,14}$', 'Телефонът може да съдържа само цифри и + в началото.')],
    )

    city = models.CharField(
        max_length=50,
        blank=True,
    )

    specialties = models.ManyToManyField(
        'catalog.Category',
        blank=True,
        related_name='mechanics',
    )

    picture = models.ImageField(
        upload_to='profile_pictures/',
        blank=True,
        null=True,
    )

    last_seen = models.DateTimeField(
        null=True,
        blank=True,
    )

    def full_name(self):
        if self.first_name or self.last_name:
            return f'{self.first_name} {self.last_name}'.strip()
        return self.user.username

    def __str__(self):
        return self.full_name()
