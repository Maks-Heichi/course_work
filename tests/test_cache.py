from django.contrib.auth import get_user_model
from django.core.cache import cache
from django.test import Client as DjangoClient
from django.test import TestCase
from django.urls import reverse

User = get_user_model()


class CacheTest(TestCase):
    def setUp(self):
        cache.clear()
        self.user = User.objects.create_user(email="cache@mail.ru", password="Testpass123!", is_verified=True, is_active=True)
        self.client = DjangoClient()
        self.client.login(email="cache@mail.ru", password="Testpass123!")

    def test_home_stats_cached(self):
        self.client.get(reverse("mailing:home"))
        self.assertIsNotNone(cache.get(f"home_stats:{self.user.pk}"))

    def test_statistics_page(self):
        response = self.client.get(reverse("mailing:statistics"))
        self.assertEqual(response.status_code, 200)
