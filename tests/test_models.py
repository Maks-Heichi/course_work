from datetime import timedelta

from django.test import TestCase
from django.utils import timezone

from mailing.models import Client, Mailing, MailingAttempt, Message


class ClientModelTest(TestCase):
    def test_str(self):
        client = Client.objects.create(email="test@mail.ru", full_name="Иван Иванов")
        self.assertEqual(str(client), "Иван Иванов")


class MailingStatusTest(TestCase):
    def setUp(self):
        self.message = Message.objects.create(subject="Тема", body="Текст")
        now = timezone.now()
        self.mailing = Mailing.objects.create(
            start_time=now,
            end_time=now + timedelta(days=1),
            message=self.message,
        )

    def test_status_created_by_default(self):
        self.assertEqual(self.mailing.status, "Создана")

    def test_status_started_after_success_attempt(self):
        MailingAttempt.objects.create(
            mailing=self.mailing,
            status="Успешно",
            server_response="ok",
        )
        self.mailing.update_status()
        self.assertEqual(self.mailing.status, "Запущена")

    def test_status_completed_when_time_ended(self):
        self.mailing.end_time = timezone.now() - timedelta(hours=1)
        self.mailing.save()
        self.mailing.update_status()
        self.assertEqual(self.mailing.status, "Завершена")
