from django.core.validators import MinValueValidator, RegexValidator
from django.db import models


class Category(models.Model):
    code = models.CharField(
        max_length=5,
        unique=True,
        validators=[RegexValidator(r'^\d+$', 'Кодът на категорията съдържа само цифри.')],
    )

    name = models.CharField(
        max_length=80,
    )

    class Meta:
        ordering = ['code']
        verbose_name = 'категория'
        verbose_name_plural = 'категории'

    def __str__(self):
        return f'{self.code}. {self.name}'


class Operation(models.Model):
    category = models.ForeignKey(
        Category,
        on_delete=models.PROTECT,
        related_name='operations',
    )

    code = models.CharField(
        max_length=10,
        unique=True,
        validators=[RegexValidator(r'^\d+\.\d+$', 'Кодът на дейността е във формат 1.1')],
    )

    name = models.CharField(
        max_length=120,
    )

    labor_price = models.DecimalField(
        max_digits=8,
        decimal_places=2,
        validators=[MinValueValidator(0)],
    )

    class Meta:
        ordering = ['code']
        verbose_name = 'дейност'
        verbose_name_plural = 'дейности'

    def __str__(self):
        return f'{self.code} {self.name}'
