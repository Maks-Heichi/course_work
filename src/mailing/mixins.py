from django.contrib.auth.mixins import LoginRequiredMixin as DjangoLoginRequiredMixin
from django.contrib.auth.mixins import UserPassesTestMixin
from django.core.exceptions import PermissionDenied
from django.shortcuts import get_object_or_404

from mailing.permissions import is_manager


class LoginRequiredMixin(DjangoLoginRequiredMixin):
    login_url = "users:login"


class OwnerQuerysetMixin:
    """Пользователь видит только свои объекты, менеджер — все."""

    def get_queryset(self):
        qs = super().get_queryset()
        if is_manager(self.request.user):
            return qs
        return qs.filter(owner=self.request.user)


class OwnerEditMixin(LoginRequiredMixin):
    """Редактировать и удалять может только владелец."""

    def dispatch(self, request, *args, **kwargs):
        if is_manager(request.user):
            raise PermissionDenied("Менеджер не может изменять чужие данные.")
        obj = self.get_object()
        if obj.owner != request.user:
            raise PermissionDenied
        return super().dispatch(request, *args, **kwargs)


class OwnerCreateMixin(LoginRequiredMixin):
    def form_valid(self, form):
        form.instance.owner = self.request.user
        return super().form_valid(form)


class ManagerRequiredMixin(LoginRequiredMixin, UserPassesTestMixin):
    def test_func(self):
        return is_manager(self.request.user)


def get_owned_object(user, model, pk):
    obj = get_object_or_404(model, pk=pk)
    if not is_manager(user) and obj.owner != user:
        raise PermissionDenied
    return obj
