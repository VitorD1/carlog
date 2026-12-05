from django.conf import settings
from django.db import models

from cars.models import Car


class Appointment(models.Model):
    class Status(models.TextChoices):
        PENDING = 'pending', 'Чака'
        ACCEPTED = 'accepted', 'Приета'
        REJECTED = 'rejected', 'Отказана'
        DONE = 'done', 'Изпълнена'

    car = models.ForeignKey(
        Car,
        on_delete=models.CASCADE,
        related_name='appointments',
    )

    preferred_date = models.DateField()

    problem = models.TextField(
        max_length=1000,
    )

    status = models.CharField(
        max_length=10,
        choices=Status.choices,
        default=Status.PENDING,
    )

    mechanic = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='accepted_appointments',
    )

    created_at = models.DateTimeField(
        auto_now_add=True,
    )

    class Meta:
        ordering = ['-preferred_date']
        verbose_name = 'заявка'
        verbose_name_plural = 'заявки'

    def __str__(self):
        return f'{self.car.plate} - {self.preferred_date}'
