from django.conf import settings
from django.core.exceptions import ValidationError
from django.core.validators import MinValueValidator
from django.db import models
from django.utils import timezone

from appointments.models import Appointment
from cars.models import Car
from catalog.models import Operation


class Protocol(models.Model):
    car = models.ForeignKey(
        Car,
        on_delete=models.CASCADE,
        related_name='protocols',
    )

    mechanic = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.PROTECT,
        related_name='protocols',
    )

    appointment = models.OneToOneField(
        Appointment,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
    )

    date = models.DateField(
        default=timezone.now,
    )

    mileage = models.PositiveIntegerField()

    operations = models.ManyToManyField(
        Operation,
        through='ProtocolOperation',
    )

    notes = models.TextField(
        blank=True,
    )

    created_at = models.DateTimeField(
        auto_now_add=True,
    )

    class Meta:
        ordering = ['-date', '-id']
        verbose_name = 'протокол'
        verbose_name_plural = 'протоколи'

    def clean(self):
        if self.car_id and self.mileage is not None:
            last = self.car.protocols.exclude(pk=self.pk).order_by('-mileage').first()
            if last and self.mileage < last.mileage:
                raise ValidationError({'mileage': f'Пробегът не може да е по-малък от последния протокол ({last.mileage} км).'})

    def labor_total(self):
        return sum(x.labor_price for x in self.protocol_operations.all())

    def parts_total(self):
        return sum(x.total() for x in self.parts.all())

    def total(self):
        return self.labor_total() + self.parts_total()

    def __str__(self):
        return f'Протокол №{self.pk} - {self.car.plate}'


class ProtocolOperation(models.Model):
    protocol = models.ForeignKey(
        Protocol,
        on_delete=models.CASCADE,
        related_name='protocol_operations',
    )

    operation = models.ForeignKey(
        Operation,
        on_delete=models.PROTECT,
    )

    labor_price = models.DecimalField(
        max_digits=8,
        decimal_places=2,
        validators=[MinValueValidator(0)],
    )

    class Meta:
        verbose_name = 'дейност в протокол'
        verbose_name_plural = 'дейности в протокол'

    def __str__(self):
        return str(self.operation)


class ProtocolPart(models.Model):
    protocol = models.ForeignKey(
        Protocol,
        on_delete=models.CASCADE,
        related_name='parts',
    )

    name = models.CharField(
        max_length=100,
    )

    quantity = models.PositiveIntegerField(
        default=1,
        validators=[MinValueValidator(1)],
    )

    unit_price = models.DecimalField(
        max_digits=8,
        decimal_places=2,
        validators=[MinValueValidator(0)],
    )

    class Meta:
        verbose_name = 'част в протокол'
        verbose_name_plural = 'части в протокол'

    def total(self):
        return self.quantity * self.unit_price

    def __str__(self):
        return self.name


class Recommendation(models.Model):
    class Status(models.TextChoices):
        PENDING = 'pending', 'Чака'
        DONE = 'done', 'Изпълнено'

    car = models.ForeignKey(
        Car,
        on_delete=models.CASCADE,
        related_name='recommendations',
    )

    mechanic = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.PROTECT,
        related_name='recommendations',
    )

    operations = models.ManyToManyField(
        Operation,
        related_name='recommendations',
    )

    note = models.TextField(
        blank=True,
    )

    due_date = models.DateField(
        null=True,
        blank=True,
    )

    due_mileage = models.PositiveIntegerField(
        null=True,
        blank=True,
    )

    status = models.CharField(
        max_length=10,
        choices=Status.choices,
        default=Status.PENDING,
    )

    reminded = models.BooleanField(
        default=False,
    )

    created_at = models.DateTimeField(
        auto_now_add=True,
    )

    class Meta:
        ordering = ['due_date']
        verbose_name = 'предписание'
        verbose_name_plural = 'предписания'

    def clean(self):
        if not self.due_date and not self.due_mileage:
            raise ValidationError('Посочете срок: дата, пробег или и двете.')

    def is_overdue(self):
        if self.status == self.Status.DONE:
            return False
        if self.due_date and self.due_date < timezone.localdate():
            return True
        if self.due_mileage and self.car.mileage >= self.due_mileage:
            return True
        return False

    def __str__(self):
        return f'Предписание за {self.car.plate}'
