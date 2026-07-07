from django.contrib.auth.models import Group
from django.core.management.base import BaseCommand

from mailing.permissions import MANAGER_GROUP


class Command(BaseCommand):
    help = "Создать группу менеджеров"

    def handle(self, *args, **options):
        group, created = Group.objects.get_or_create(name=MANAGER_GROUP)
        if created:
            self.stdout.write(self.style.SUCCESS(f'Группа "{MANAGER_GROUP}" создана'))
        else:
            self.stdout.write(f'Группа "{MANAGER_GROUP}" уже существует')
