"""Кешированная статистика и отчёты."""

from django.core.cache import cache
from django.db.models import Count, Q
from django.utils import timezone

from mailing.models import Client, Mailing, MailingAttempt
from mailing.permissions import is_manager

CACHE_TTL = 300


def _cache_key(prefix, user):
    scope = "all" if is_manager(user) else str(user.pk)
    return f"{prefix}:{scope}"


def get_home_stats(user):
    """Статистика для главной страницы (серверный кеш)."""
    key = _cache_key("home_stats", user)
    stats = cache.get(key)
    if stats is not None:
        return stats

    now = timezone.now()
    mailings = Mailing.objects.all()
    clients = Client.objects.all()
    if not is_manager(user):
        mailings = mailings.filter(owner=user)
        clients = clients.filter(owner=user)

    Mailing.refresh_all_statuses()
    stats = {
        "total_mailings": mailings.count(),
        "active_mailings": mailings.filter(
            status=Mailing.STATUS_STARTED,
            is_enabled=True,
            start_time__lte=now,
            end_time__gte=now,
        ).count(),
        "unique_recipients": clients.count(),
    }
    cache.set(key, stats, CACHE_TTL)
    return stats


def get_user_report(user):
    """Отчёт: успешные/неуспешные попытки и отправленные сообщения."""
    key = _cache_key("user_report", user)
    report = cache.get(key)
    if report is not None:
        return report

    attempts = MailingAttempt.objects.all()
    if not is_manager(user):
        attempts = attempts.filter(mailing__owner=user)

    agg = attempts.aggregate(
        success=Count("id", filter=Q(status="Успешно")),
        failed=Count("id", filter=Q(status="Не успешно")),
    )
    report = {
        "success_attempts": agg["success"] or 0,
        "failed_attempts": agg["failed"] or 0,
        "sent_messages": agg["success"] or 0,
    }
    cache.set(key, report, CACHE_TTL)
    return report


def invalidate_user_cache(user):
    cache.delete(f"home_stats:{user.pk}")
    cache.delete(f"user_report:{user.pk}")
    cache.delete("home_stats:all")
    cache.delete("user_report:all")
