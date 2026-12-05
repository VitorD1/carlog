from django.contrib.auth.models import Group, Permission
from django.db.models.signals import post_migrate
from django.dispatch import receiver

GROUPS = {
    'Mechanics': [
        'view_car',
        'view_appointment', 'change_appointment',
        'view_protocol', 'add_protocol', 'change_protocol', 'delete_protocol',
        'view_recommendation', 'add_recommendation', 'change_recommendation', 'delete_recommendation',
        'view_category', 'view_operation',
    ],
    'Managers': [
        'view_car', 'view_appointment', 'view_protocol', 'view_recommendation',
        'view_category', 'add_category', 'change_category', 'delete_category',
        'view_operation', 'add_operation', 'change_operation', 'delete_operation',
        'view_profile', 'change_profile',
    ],
}


@receiver(post_migrate)
def create_groups(sender, **kwargs):
    for name, codenames in GROUPS.items():
        group, created = Group.objects.get_or_create(name=name)
        group.permissions.add(*Permission.objects.filter(codename__in=codenames))
