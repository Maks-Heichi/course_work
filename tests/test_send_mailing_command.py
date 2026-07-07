from datetime import timedelta
from io import StringIO

from django.contrib.auth import get_user_model
from django.core.management import call_command
from django.core.management.base import CommandError
from django.test import TestCase
from django.utils import timezone

from mailing.models import Client, Mailing, Message

User = get_user_model()


class SendMailingCommandTest(TestCase):
    def setUp(self):
        user = User.objects.create_user(email="cmd@mail.ru", password="Testpass123!", is_verified=True, is_active=True)
        client = Client.objects.create(email="cmd@mail.ru", full_name="Анна", owner=user)
        message = Message.objects.create(subject="Новости", body="Текст", owner=user)
        now = timezone.now()
        self.mailing = Mailing.objects.create(
            start_time=now - timedelta(hours=1),
            end_time=now + timedelta(days=1),
            message=message,
            owner=user,
        )
        self.mailing.recipients.add(client)

    def test_command_sends_mailing(self):
        out = StringIO()
        call_command("send_mailing", self.mailing.pk, stdout=out)
        self.assertIn("Успешно: 1", out.getvalue())

    def test_command_error_if_no_mailing(self):
        with self.assertRaises(CommandError):
            call_command("send_mailing", 9999)
