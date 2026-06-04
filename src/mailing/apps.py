from django.apps import AppConfig


class MailingConfig(AppConfig):
    """Приложение для управления рассылками."""

    default_auto_field = "django.db.models.BigAutoField"
    name = "mailing"
    verbose_name = "Рассылки"
