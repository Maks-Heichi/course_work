from django.test import TestCase

from mailing.forms import ClientForm, MessageForm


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
