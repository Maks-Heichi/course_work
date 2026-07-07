from django import template

from mailing.permissions import is_manager

register = template.Library()


@register.filter
def is_manager_user(user):
    return is_manager(user)
