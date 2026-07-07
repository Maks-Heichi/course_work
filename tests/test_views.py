from datetime import timedelta
from unittest.mock import patch

from django.contrib.auth import get_user_model
from django.test import Client as DjangoClient
from django.test import TestCase
from django.urls import reverse
from django.utils import timezone

from mailing.models import Client, Mailing, Message
from mailing.services import send_mailing

User = get_user_model()


def create_verified_user(email="user@mail.ru"):
    return User.objects.create_user(
        email=email,
        password="Testpass123!",
        is_verified=True,
        is_active=True,
    )


class PagesTest(TestCase):
    def setUp(self):
        self.user = create_verified_user()
        self.client = DjangoClient()
        self.client.login(email=self.user.email, password="Testpass123!")

    def test_home_page(self):
        response = self.client.get(reverse("mailing:home"))
        self.assertEqual(response.status_code, 200)

    def test_client_list_page(self):
        response = self.client.get(reverse("mailing:client_list"))
        self.assertEqual(response.status_code, 200)

    def test_message_list_page(self):
        response = self.client.get(reverse("mailing:message_list"))
        self.assertEqual(response.status_code, 200)

    def test_mailing_list_page(self):
        response = self.client.get(reverse("mailing:mailing_list"))
        self.assertEqual(response.status_code, 200)


class SendMailingTest(TestCase):
    def setUp(self):
        self.user = create_verified_user()
        self.client_obj = Client.objects.create(email="user@mail.ru", full_name="Петр", owner=self.user)
        self.message = Message.objects.create(subject="Привет", body="Текст письма", owner=self.user)
        now = timezone.now()
        self.mailing = Mailing.objects.create(
            start_time=now - timedelta(hours=1),
            end_time=now + timedelta(days=1),
            message=self.message,
            owner=self.user,
        )
        self.mailing.recipients.add(self.client_obj)

    def test_send_mailing_creates_attempts_via_bulk(self):
        result = send_mailing(self.mailing)

        self.assertIsNotNone(result)
        ok, err = result
        self.assertEqual(ok, 1)
        self.assertEqual(err, 0)
        self.assertEqual(self.mailing.mailingattempt_set.count(), 1)

    def test_send_mailing_blocked_outside_period(self):
        now = timezone.now()
        self.mailing.start_time = now + timedelta(hours=1)
        self.mailing.end_time = now + timedelta(days=1)
        self.mailing.save()

        result = send_mailing(self.mailing)

        self.assertIsNone(result)
        self.assertEqual(self.mailing.mailingattempt_set.count(), 0)

    @patch("mailing.services.send_mail", side_effect=Exception("SMTP error"))
    def test_send_mailing_records_failed_attempt(self, _mock_send):
        result = send_mailing(self.mailing)

        self.assertIsNotNone(result)
        ok, err = result
        self.assertEqual(ok, 0)
        self.assertEqual(err, 1)
        attempt = self.mailing.mailingattempt_set.get()
        self.assertEqual(attempt.status, "Не успешно")
        self.assertIn("SMTP error", attempt.server_response)
