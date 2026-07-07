"""Формы для добавления и редактирования на сайте."""

from django import forms
from django.utils import timezone

from mailing.models import Client, Mailing, Message

DATETIME_FORMAT = "%Y-%m-%dT%H:%M"


def _as_naive(value):
    """Убирает часовой пояс у даты и времени из формы."""
    if not value:
        return value
    if timezone.is_aware(value):
        return timezone.make_naive(value)
    return value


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
            "start_time": forms.DateTimeInput(
                attrs={"type": "datetime-local"},
                format=DATETIME_FORMAT,
            ),
            "end_time": forms.DateTimeInput(
                attrs={"type": "datetime-local"},
                format=DATETIME_FORMAT,
            ),
            "recipients": forms.CheckboxSelectMultiple(),
        }

    def __init__(self, *args, user=None, **kwargs):
        self.user = user
        super().__init__(*args, **kwargs)
        self.fields["recipients"].required = False
        if user:
            self.fields["message"].queryset = Message.objects.filter(owner=user)
            self.fields["recipients"].queryset = Client.objects.filter(owner=user)
        for field_name in ("start_time", "end_time"):
            self.fields[field_name].input_formats = [DATETIME_FORMAT, "%Y-%m-%d %H:%M:%S", "%Y-%m-%d %H:%M"]
            value = getattr(self.instance, field_name, None)
            if value:
                self.initial[field_name] = _as_naive(value).strftime(DATETIME_FORMAT)

    def clean_start_time(self):
        start_time = _as_naive(self.cleaned_data.get("start_time"))
        if start_time and start_time.date() < timezone.now().date():
            if not self.instance.pk or _as_naive(self.instance.start_time) != start_time:
                raise forms.ValidationError("Дата начала не может быть в прошлом.")
        return start_time

    def clean_end_time(self):
        return _as_naive(self.cleaned_data.get("end_time"))

    def clean(self):
        cleaned_data = super().clean()
        start_time = cleaned_data.get("start_time")
        end_time = cleaned_data.get("end_time")

        if start_time and end_time and start_time >= end_time:
            raise forms.ValidationError("Дата начала должна быть раньше даты окончания.")

        return cleaned_data
