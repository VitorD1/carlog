from celery import shared_task
from django.core.mail import send_mail

from protocols.models import Protocol, Recommendation


@shared_task
def send_protocol_email(protocol_pk):
    protocol = Protocol.objects.get(pk=protocol_pk)
    owner = protocol.car.owner
    send_mail(
        f'CarLog: протокол №{protocol.pk} за {protocol.car.plate}',
        f'Здравейте, {owner.profile.full_name()}!\n\n'
        f'Механикът издаде протокол №{protocol.pk} за {protocol.car}.\n'
        f'Можете да го видите и принтирате в профила си в CarLog.',
        None,
        [owner.email],
    )


@shared_task
def remind_recommendations():
    count = 0
    recommendations = Recommendation.objects.filter(status=Recommendation.Status.PENDING, reminded=False)
    for recommendation in recommendations:
        if recommendation.is_overdue():
            owner = recommendation.car.owner
            operations = ', '.join(str(x) for x in recommendation.operations.all())
            send_mail(
                f'CarLog: време е за сервиз на {recommendation.car.plate}',
                f'Здравейте, {owner.profile.full_name()}!\n\n'
                f'Дошло е време за: {operations}.\n'
                f'Запишете посещение в CarLog.',
                None,
                [owner.email],
            )
            recommendation.reminded = True
            recommendation.save()
            count += 1
    return count
