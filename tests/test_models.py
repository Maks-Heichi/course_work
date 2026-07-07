from datetime import timedelta

from django.contrib.auth import get_user_model
from django.test import TestCase
from django.utils import timezone

from mailing.forms import MailingForm
from mailing.models import Client, Mailing, Message

User = get_user_model()


class ClientModelTest(TestCase):
    def test_str(self):
        client = Client.objects.create(email="test@mail.ru", full_name="Иван Иванов")
        self.assertEqual(str(client), "Иван Иванов")


class MailingStatusTest(TestCase):
    def setUp(self):
        user = User.objects.create_user(email="m@mail.ru", password="Testpass123!", is_verified=True, is_active=True)
        self.message = Message.objects.create(subject="Тема", body="Текст", owner=user)
        now = timezone.now()
        self.mailing = Mailing.objects.create(
            start_time=now + timedelta(hours=1),
            end_time=now + timedelta(days=1),
            message=self.message,
            owner=user,
        )

    def test_status_created_before_start(self):
        self.mailing.update_status()
        self.assertEqual(self.mailing.status, "Создана")

    def test_status_started_during_period(self):
        now = timezone.now()
        self.mailing.start_time = now - timedelta(hours=1)
        self.mailing.end_time = now + timedelta(hours=1)
        self.mailing.save()
        self.mailing.update_status()
        self.assertEqual(self.mailing.status, "Запущена")

    def test_status_completed_when_time_ended(self):
        now = timezone.now()
        self.mailing.start_time = now - timedelta(days=2)
        self.mailing.end_time = now - timedelta(hours=1)
        self.mailing.save()
        self.mailing.update_status()
        self.assertEqual(self.mailing.status, "Завершена")

    def test_can_send_now_only_in_period(self):
        now = timezone.now()
        self.mailing.start_time = now - timedelta(hours=1)
        self.mailing.end_time = now + timedelta(hours=1)
        self.mailing.save()
        self.assertTrue(self.mailing.can_send_now())

        self.mailing.end_time = now - timedelta(minutes=1)
        self.mailing.save()
        self.assertFalse(self.mailing.can_send_now())


class MailingFormSendIntegrationTest(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(email="f@mail.ru", password="Testpass123!", is_verified=True, is_active=True)
        self.message = Message.objects.create(subject="Тема", body="Текст", owner=self.user)
        self.client_obj = Client.objects.create(email="send@mail.ru", full_name="Тест", owner=self.user)
        now = timezone.now()
        self.mailing = Mailing.objects.create(
            start_time=now + timedelta(days=1),
            end_time=now + timedelta(days=2),
            message=self.message,
            owner=self.user,
        )
        self.mailing.recipients.add(self.client_obj)

    def test_update_form_allows_send_in_active_period(self):
        from mailing.services import send_mailing

        now = timezone.now()
        start = (now - timedelta(minutes=10)).strftime("%Y-%m-%dT%H:%M")
        end = (now + timedelta(days=1)).strftime("%Y-%m-%dT%H:%M")
        form = MailingForm(
            data={
                "start_time": start,
                "end_time": end,
                "message": self.message.pk,
                "recipients": [self.client_obj.pk],
            },
            instance=self.mailing,
            user=self.user,
        )
        self.assertTrue(form.is_valid(), form.errors)
        form.save()
        self.mailing.refresh_from_db()

        self.mailing.update_status()
        self.assertEqual(self.mailing.status, "Запущена")
        self.assertTrue(self.mailing.can_send_now())
        self.assertIsNotNone(send_mailing(self.mailing))
