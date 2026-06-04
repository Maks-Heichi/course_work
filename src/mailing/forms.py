"""Формы для добавления и редактирования на сайте."""

from django import forms

from mailing.models import Client, Mailing, Message


class ClientForm(forms.ModelForm):
    """Форма получателя рассылки."""
    class Meta:
        model = Client
        fields = ["email", "full_name", "comment"]


class MessageForm(forms.ModelForm):
    """Форма сообщения."""
    class Meta:
        model = Message
        fields = ["subject", "body"]


class MailingForm(forms.ModelForm):
    """Форма рассылки."""
    class Meta:
        model = Mailing
        fields = ["start_time", "end_time", "message", "recipients"]
        widgets = {
            "recipients": forms.CheckboxSelectMultiple(),
        }
