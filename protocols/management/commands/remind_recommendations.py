from django.core.management.base import BaseCommand

from protocols.tasks import remind_recommendations


class Command(BaseCommand):
    help = 'Изпраща напомняния за предписания с изтекъл срок.'

    def handle(self, *args, **options):
        count = remind_recommendations()
        self.stdout.write(f'Изпратени напомняния: {count}')
