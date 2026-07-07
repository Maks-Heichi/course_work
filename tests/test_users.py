from datetime import timedelta

from django.contrib.auth import get_user_model
from django.contrib.auth.models import Group
from django.test import Client as DjangoClient
from django.test import TestCase
from django.urls import reverse
from django.utils import timezone

from mailing.models import Client, Mailing, Message
from mailing.permissions import MANAGER_GROUP

User = get_user_model()


class AuthTest(TestCase):
    def test_register_and_verify(self):
        client = DjangoClient()
        response = client.post(
            reverse("users:register"),
            {"email": "new@mail.ru", "password1": "Testpass123!", "password2": "Testpass123!"},
        )
        self.assertEqual(response.status_code, 302)
        user = User.objects.get(email="new@mail.ru")
        self.assertFalse(user.is_verified)
        response = client.get(reverse("users:verify_email", kwargs={"token": user.verification_token}))
        self.assertEqual(response.status_code, 302)
        user.refresh_from_db()
        self.assertTrue(user.is_verified)

    def test_login_after_verify(self):
        user = User.objects.create_user(email="login@mail.ru", password="Testpass123!")
        user.is_verified = True
        user.is_active = True
        user.save()
        client = DjangoClient()
        logged_in = client.login(email="login@mail.ru", password="Testpass123!")
        self.assertTrue(logged_in)


class AccessTest(TestCase):
    def setUp(self):
        self.user1 = User.objects.create_user(email="u1@mail.ru", password="Testpass123!", is_verified=True, is_active=True)
        self.user2 = User.objects.create_user(email="u2@mail.ru", password="Testpass123!", is_verified=True, is_active=True)
        self.client1 = DjangoClient()
        self.client1.login(email="u1@mail.ru", password="Testpass123!")
        self.own = Client.objects.create(email="c1@mail.ru", full_name="Свой", owner=self.user1)
        Client.objects.create(email="c2@mail.ru", full_name="Чужой", owner=self.user2)

    def test_user_sees_only_own_clients(self):
        response = self.client1.get(reverse("mailing:client_list"))
        self.assertContains(response, "Свой")
        self.assertNotContains(response, "Чужой")


class ManagerTest(TestCase):
    def setUp(self):
        Group.objects.get_or_create(name=MANAGER_GROUP)
        self.manager = User.objects.create_user(email="mgr@mail.ru", password="Testpass123!", is_verified=True, is_active=True)
        self.manager.groups.add(Group.objects.get(name=MANAGER_GROUP))
        self.owner = User.objects.create_user(email="own@mail.ru", password="Testpass123!", is_verified=True, is_active=True)
        message = Message.objects.create(subject="Т", body="Т", owner=self.owner)
        now = timezone.now()
        self.mailing = Mailing.objects.create(
            start_time=now - timedelta(hours=1),
            end_time=now + timedelta(days=1),
            message=message,
            owner=self.owner,
        )

    def test_manager_can_disable_mailing(self):
        client = DjangoClient()
        client.login(email="mgr@mail.ru", password="Testpass123!")
        response = client.post(reverse("mailing:manager_disable_mailing", kwargs={"pk": self.mailing.pk}))
        self.assertEqual(response.status_code, 302)
        self.mailing.refresh_from_db()
        self.assertFalse(self.mailing.is_enabled)

    def test_superuser_can_open_manager_users(self):
        admin = User.objects.create_superuser(email="admin@mail.ru", password="Testpass123!")
        client = DjangoClient()
        client.login(email="admin@mail.ru", password="Testpass123!")
        response = client.get(reverse("mailing:manager_users"))
        self.assertEqual(response.status_code, 200)
