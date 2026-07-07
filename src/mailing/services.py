"""Логика отправки рассылок."""

from django.conf import settings
from django.core.mail import send_mail

from mailing.cache_services import invalidate_user_cache
from mailing.models import MailingAttempt


def send_mailing(mailing):
    """Отправляет письма всем получателям рассылки."""
    mailing.update_status()
    if not mailing.can_send_now():
        return None

    attempts = []
    ok = err = 0
    msg = mailing.message

    for client in mailing.recipients.all():
        try:
            send_mail(
                subject=msg.subject,
                message=msg.body,
                from_email=settings.DEFAULT_FROM_EMAIL,
                recipient_list=[client.email],
                fail_silently=False,
            )
            attempts.append(
                MailingAttempt(
                    mailing=mailing,
                    status="Успешно",
                    server_response="Отправлено",
                )
            )
            ok += 1
        except Exception as e:
            attempts.append(
                MailingAttempt(
                    mailing=mailing,
                    status="Не успешно",
                    server_response=str(e),
                )
            )
            err += 1

    if attempts:
        MailingAttempt.objects.bulk_create(attempts)

    mailing.update_status()
    if mailing.owner_id:
        invalidate_user_cache(mailing.owner)
    return ok, err
