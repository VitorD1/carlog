from django.conf import settings
from django.core.validators import MinValueValidator, MaxValueValidator, RegexValidator
from django.db import models


class Car(models.Model):
    owner = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='cars',
    )

    plate = models.CharField(
        max_length=10,
        unique=True,
        validators=[RegexValidator(r'^[A-Z]{1,2}\d{4}[A-Z]{2}$', 'Номерът е във формат CA1234AB, с латински главни букви.')],
        error_messages={'unique': 'Вече има кола с този регистрационен номер.'},
    )

    make = models.CharField(
        max_length=30,
    )

    model = models.CharField(
        max_length=30,
    )

    year = models.PositiveIntegerField(
        validators=[MinValueValidator(1950), MaxValueValidator(2027)],
    )

    vin = models.CharField(
        max_length=17,
        blank=True,
        validators=[RegexValidator(r'^[A-HJ-NPR-Z0-9]{17}$', 'VIN номерът е от 17 знака, без I, O и Q.')],
    )

    mileage = models.PositiveIntegerField(
        default=0,
    )

    photo = models.ImageField(
        upload_to='cars/',
        blank=True,
        null=True,
    )

    created_at = models.DateTimeField(
        auto_now_add=True,
    )

    class Meta:
        ordering = ['make', 'model']
        verbose_name = 'кола'
        verbose_name_plural = 'коли'

    def __str__(self):
        return f'{self.make} {self.model} ({self.plate})'
