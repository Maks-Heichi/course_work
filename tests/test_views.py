from datetime import timedelta

from django.test import Client as DjangoClient
from django.test import TestCase
from django.urls import reverse
from django.utils import timezone

from mailing.models import Client, Mailing, Message
from mailing.views import send_mailing


class PagesTest(TestCase):
    def test_home_page(self):
        response = DjangoClient().get(reverse("mailing:home"))
        self.assertEqual(response.status_code, 200)

    def test_client_list_page(self):
        response = DjangoClient().get(reverse("mailing:client_list"))
        self.assertEqual(response.status_code, 200)

    def test_message_list_page(self):
        response = DjangoClient().get(reverse("mailing:message_list"))
        self.assertEqual(response.status_code, 200)

    def test_mailing_list_page(self):
        response = DjangoClient().get(reverse("mailing:mailing_list"))
        self.assertEqual(response.status_code, 200)


class SendMailingTest(TestCase):
    def test_send_mailing_creates_attempts(self):
        client = Client.objects.create(email="user@mail.ru", full_name="Петр")
        message = Message.objects.create(subject="Привет", body="Текст письма")
        now = timezone.now()
        mailing = Mailing.objects.create(
            start_time=now,
            end_time=now + timedelta(days=1),
            message=message,
        )
        mailing.recipients.add(client)

        ok, err = send_mailing(mailing)

        self.assertEqual(ok, 1)
        self.assertEqual(err, 0)
        self.assertEqual(mailing.mailingattempt_set.count(), 1)
