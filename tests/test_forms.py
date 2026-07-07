from datetime import timedelta

from django.contrib.auth import get_user_model
from django.test import TestCase
from django.utils import timezone

from mailing.forms import ClientForm, MailingForm, MessageForm
from mailing.models import Message

User = get_user_model()


class ClientFormTest(TestCase):
    def test_valid_form(self):
        form = ClientForm(
            data={
                "email": "client@mail.ru",
                "full_name": "Сергей",
                "comment": "тест",
            }
        )
        self.assertTrue(form.is_valid())


class MessageFormTest(TestCase):
    def test_valid_form(self):
        form = MessageForm(data={"subject": "Тема", "body": "Текст"})
        self.assertTrue(form.is_valid())


class MailingFormTest(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(email="forms@mail.ru", password="Testpass123!", is_verified=True, is_active=True)
        self.message = Message.objects.create(subject="Тема", body="Текст", owner=self.user)

    def test_start_time_in_past_invalid(self):
        now = timezone.now()
        form = MailingForm(
            data={
                "start_time": now - timedelta(days=1),
                "end_time": now + timedelta(days=1),
                "message": self.message.pk,
                "recipients": [],
            }
        )
        self.assertFalse(form.is_valid())
        self.assertIn("start_time", form.errors)

    def test_start_time_today_is_valid(self):
        now = timezone.now()
        start = now.replace(hour=0, minute=0, second=0, microsecond=0)
        end = now + timedelta(days=1)
        form = MailingForm(
            data={
                "start_time": start.strftime("%Y-%m-%dT%H:%M"),
                "end_time": end.strftime("%Y-%m-%dT%H:%M"),
                "message": self.message.pk,
                "recipients": [],
            }
        )
        self.assertTrue(form.is_valid(), form.errors)

    def test_start_time_after_end_time_invalid(self):
        now = timezone.now()
        form = MailingForm(
            data={
                "start_time": now + timedelta(days=2),
                "end_time": now + timedelta(days=1),
                "message": self.message.pk,
                "recipients": [],
            }
        )
        self.assertFalse(form.is_valid())
