from datetime import timedelta
from io import StringIO

from django.core.management import call_command
from django.core.management.base import CommandError
from django.test import TestCase
from django.utils import timezone

from mailing.models import Client, Mailing, Message


class SendMailingCommandTest(TestCase):
    def setUp(self):
        client = Client.objects.create(email="cmd@mail.ru", full_name="Анна")
        message = Message.objects.create(subject="Новости", body="Текст")
        now = timezone.now()
        self.mailing = Mailing.objects.create(
            start_time=now,
            end_time=now + timedelta(days=1),
            message=message,
        )
        self.mailing.recipients.add(client)

    def test_command_sends_mailing(self):
        out = StringIO()
        call_command("send_mailing", self.mailing.pk, stdout=out)
        self.assertIn("Успешно: 1", out.getvalue())

    def test_command_error_if_no_mailing(self):
        with self.assertRaises(CommandError):
            call_command("send_mailing", 9999)
