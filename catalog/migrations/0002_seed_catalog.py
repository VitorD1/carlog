from django.db import migrations

CATALOG = [
    ('1', 'Смяна на части по кормилното управление', [
        ('1.1', 'Смяна на външен накрайник', 40),
        ('1.2', 'Смяна на вътрешен накрайник', 50),
        ('1.3', 'Смяна на маншон на кормилна рейка', 60),
    ]),
    ('2', 'Смяна на части по ходовата част', [
        ('2.1', 'Смяна на преден амортисьор', 70),
        ('2.2', 'Смяна на носач', 60),
        ('2.3', 'Смяна на тампон на стабилизираща щанга', 30),
    ]),
    ('3', 'Обслужване на двигателя', [
        ('3.1', 'Смяна на двигателно масло и маслен филтър', 30),
        ('3.2', 'Смяна на въздушен филтър', 15),
        ('3.3', 'Смяна на горивен филтър', 35),
    ]),
    ('4', 'Диагностика', [
        ('4.1', 'Компютърна диагностика', 40),
        ('4.2', 'Диагностика на ходова част', 30),
    ]),
    ('5', 'Обслужване на климатичната система', [
        ('5.1', 'Зареждане с хладилен агент', 60),
        ('5.2', 'Смяна на филтър купе', 15),
        ('5.3', 'Дезинфекция на климатичната система', 25),
    ]),
    ('6', 'Обслужване на скоростната кутия', [
        ('6.1', 'Смяна на масло на ръчна скоростна кутия', 40),
        ('6.2', 'Смяна на масло на автоматична скоростна кутия', 90),
        ('6.3', 'Смяна на съединител', 250),
    ]),
    ('7', 'Други', [
        ('7.1', 'Смяна на чистачки', 10),
        ('7.2', 'Смяна на крушка', 10),
    ]),
]


def add_catalog(apps, schema_editor):
    Category = apps.get_model('catalog', 'Category')
    Operation = apps.get_model('catalog', 'Operation')

    for code, name, operations in CATALOG:
        category = Category.objects.create(code=code, name=name)
        for op_code, op_name, price in operations:
            Operation.objects.create(category=category, code=op_code, name=op_name, labor_price=price)


def remove_catalog(apps, schema_editor):
    Operation = apps.get_model('catalog', 'Operation')
    Category = apps.get_model('catalog', 'Category')
    Operation.objects.all().delete()
    Category.objects.all().delete()


class Migration(migrations.Migration):

    dependencies = [
        ('catalog', '0001_initial'),
    ]

    operations = [
        migrations.RunPython(add_catalog, remove_catalog),
    ]
