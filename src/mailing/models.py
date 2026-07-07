from django.db import models
from django.utils import timezone


def _as_naive(value):
    if not value:
        return value
    if timezone.is_aware(value):
        return timezone.make_naive(value)
    return value


class Client(models.Model):
    """Получатель рассылки."""

    email = models.EmailField(verbose_name="Email")
    full_name = models.CharField(max_length=255, verbose_name="Ф. И. О.")
    comment = models.TextField(blank=True, verbose_name="Комментарий")
    owner = models.ForeignKey(
        "users.User",
        on_delete=models.CASCADE,
        related_name="clients",
        verbose_name="Владелец",
        null=True,
        blank=True,
    )

    class Meta:
        verbose_name = "Получатель рассылки"
        verbose_name_plural = "Получатели рассылки"
        constraints = [
            models.UniqueConstraint(
                fields=["owner", "email"],
                name="unique_client_email_per_owner",
            ),
        ]

    def __str__(self):
        return self.full_name


class Message(models.Model):
    """Сообщение для рассылки."""

    subject = models.CharField(max_length=255, verbose_name="Тема письма")
    body = models.TextField(verbose_name="Тело письма")
    owner = models.ForeignKey(
        "users.User",
        on_delete=models.CASCADE,
        related_name="messages",
        verbose_name="Владелец",
        null=True,
        blank=True,
    )

    class Meta:
        verbose_name = "Сообщение"
        verbose_name_plural = "Сообщения"

    def __str__(self):
        return self.subject


class Mailing(models.Model):
    """Рассылка сообщений клиентам."""

    STATUS_CREATED = "Создана"
    STATUS_STARTED = "Запущена"
    STATUS_COMPLETED = "Завершена"

    STATUS_CHOICES = [
        (STATUS_CREATED, STATUS_CREATED),
        (STATUS_STARTED, STATUS_STARTED),
        (STATUS_COMPLETED, STATUS_COMPLETED),
    ]

    start_time = models.DateTimeField(verbose_name="Дата и время первой отправки")
    end_time = models.DateTimeField(verbose_name="Дата и время окончания отправки")
    status = models.CharField(
        max_length=20,
        choices=STATUS_CHOICES,
        default=STATUS_CREATED,
        verbose_name="Статус",
    )
    message = models.ForeignKey(Message, on_delete=models.PROTECT, verbose_name="Сообщение")
    recipients = models.ManyToManyField(Client, verbose_name="Получатели")
    owner = models.ForeignKey(
        "users.User",
        on_delete=models.CASCADE,
        related_name="mailings",
        verbose_name="Владелец",
        null=True,
        blank=True,
    )
    is_enabled = models.BooleanField(default=True, verbose_name="Активна")

    class Meta:
        verbose_name = "Рассылка"
        verbose_name_plural = "Рассылки"

    def __str__(self):
        return f"Рассылка {self.pk}"

    def _now(self):
        return _as_naive(timezone.now())

    def _dt(self, value):
        return _as_naive(value)

    def _compute_status(self):
        now = self._now()
        start = self._dt(self.start_time)
        end = self._dt(self.end_time)
        if now < start:
            return self.STATUS_CREATED
        if now <= end:
            return self.STATUS_STARTED
        return self.STATUS_COMPLETED

    def update_status(self):
        """Пересчитывает статус по текущему времени."""
        new_status = self._compute_status()
        if self.status != new_status:
            self.status = new_status
            self.save(update_fields=["status"])

    def can_send_now(self):
        """Проверяет, разрешена ли отправка сейчас."""
        if not self.is_enabled:
            return False
        now = self._now()
        return self._dt(self.start_time) <= now <= self._dt(self.end_time)

    @classmethod
    def refresh_all_statuses(cls):
        for mailing in cls.objects.all():
            mailing.update_status()


class MailingAttempt(models.Model):
    """Попытка отправки письма по рассылке."""

    attempt_time = models.DateTimeField(auto_now_add=True, verbose_name="Дата и время попытки")
    status = models.CharField(max_length=20, verbose_name="Статус")
    server_response = models.TextField(verbose_name="Ответ почтового сервера")
    mailing = models.ForeignKey(Mailing, on_delete=models.CASCADE, verbose_name="Рассылка")

    class Meta:
        verbose_name = "Попытка рассылки"
        verbose_name_plural = "Попытки рассылок"

    def __str__(self):
        return f"{self.mailing_id} - {self.status}"
