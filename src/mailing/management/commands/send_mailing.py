"""Команда: python manage.py send_mailing <id>"""

from django.core.management.base import BaseCommand, CommandError

from mailing.models import Mailing
from mailing.services import send_mailing


class Command(BaseCommand):
    help = "Отправить рассылку: python manage.py send_mailing 1"

    def add_arguments(self, parser):
        parser.add_argument("mailing_id", type=int)

    def handle(self, *args, **options):
        try:
            mailing = Mailing.objects.get(pk=options["mailing_id"])
        except Mailing.DoesNotExist:
            raise CommandError("Рассылка не найдена")

        if not mailing.recipients.exists():
            raise CommandError("Нет получателей")

        result = send_mailing(mailing)
        if result is None:
            raise CommandError(
                "Отправка не разрешена: текущее время вне периода рассылки."
            )

        ok, err = result
        self.stdout.write(f"Успешно: {ok}, ошибок: {err}. Статус: {mailing.status}")
