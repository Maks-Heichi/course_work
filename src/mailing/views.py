"""Страницы приложения."""

from django.contrib import messages
from django.contrib.auth import get_user_model
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse_lazy
from django.views.decorators.cache import cache_control
from django.views.generic import CreateView, DeleteView, DetailView, ListView, TemplateView, UpdateView, View

from mailing.cache_services import get_home_stats, get_user_report, invalidate_user_cache
from mailing.forms import ClientForm, MailingForm, MessageForm
from mailing.mixins import (
    LoginRequiredMixin,
    ManagerRequiredMixin,
    OwnerCreateMixin,
    OwnerEditMixin,
    OwnerQuerysetMixin,
    get_owned_object,
)
from mailing.models import Client, Mailing, Message
from mailing.permissions import is_manager
from mailing.services import send_mailing

User = get_user_model()


@cache_control(max_age=300, private=True)
def home(request):
    if not request.user.is_authenticated:
        return redirect("users:login")
    stats = get_home_stats(request.user)
    return render(request, "mailing/home.html", stats)


class ClientListView(LoginRequiredMixin, OwnerQuerysetMixin, ListView):
    model = Client
    context_object_name = "clients"
    template_name = "mailing/client_list.html"


class ClientDetailView(LoginRequiredMixin, OwnerQuerysetMixin, DetailView):
    model = Client
    context_object_name = "client"
    template_name = "mailing/client_detail.html"


class ClientCreateView(OwnerCreateMixin, CreateView):
    model = Client
    form_class = ClientForm
    template_name = "mailing/form.html"
    success_url = reverse_lazy("mailing:client_list")

    def form_valid(self, form):
        response = super().form_valid(form)
        invalidate_user_cache(self.request.user)
        return response


class ClientUpdateView(OwnerEditMixin, UpdateView):
    model = Client
    form_class = ClientForm
    template_name = "mailing/form.html"
    success_url = reverse_lazy("mailing:client_list")

    def form_valid(self, form):
        response = super().form_valid(form)
        invalidate_user_cache(self.request.user)
        return response


class ClientDeleteView(OwnerEditMixin, DeleteView):
    model = Client
    template_name = "mailing/confirm_delete.html"
    success_url = reverse_lazy("mailing:client_list")

    def form_valid(self, form):
        response = super().form_valid(form)
        invalidate_user_cache(self.request.user)
        return response


class MessageListView(LoginRequiredMixin, OwnerQuerysetMixin, ListView):
    model = Message
    context_object_name = "messages_list"
    template_name = "mailing/message_list.html"


class MessageDetailView(LoginRequiredMixin, OwnerQuerysetMixin, DetailView):
    model = Message
    context_object_name = "message_obj"
    template_name = "mailing/message_detail.html"


class MessageCreateView(OwnerCreateMixin, CreateView):
    model = Message
    form_class = MessageForm
    template_name = "mailing/form.html"
    success_url = reverse_lazy("mailing:message_list")


class MessageUpdateView(OwnerEditMixin, UpdateView):
    model = Message
    form_class = MessageForm
    template_name = "mailing/form.html"
    success_url = reverse_lazy("mailing:message_list")


class MessageDeleteView(OwnerEditMixin, DeleteView):
    model = Message
    template_name = "mailing/confirm_delete.html"
    success_url = reverse_lazy("mailing:message_list")


class MailingListView(LoginRequiredMixin, OwnerQuerysetMixin, ListView):
    model = Mailing
    context_object_name = "mailings"
    template_name = "mailing/mailing_list.html"

    def get_queryset(self):
        Mailing.refresh_all_statuses()
        return super().get_queryset()


class MailingDetailView(LoginRequiredMixin, OwnerQuerysetMixin, DetailView):
    model = Mailing
    context_object_name = "mailing"
    template_name = "mailing/mailing_detail.html"

    def get_object(self, queryset=None):
        obj = super().get_object(queryset)
        obj.update_status()
        return obj

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["attempts"] = self.object.mailingattempt_set.all()
        context["can_edit"] = not is_manager(self.request.user) and self.object.owner == self.request.user
        return context


class MailingCreateView(OwnerCreateMixin, CreateView):
    model = Mailing
    form_class = MailingForm
    template_name = "mailing/form.html"
    success_url = reverse_lazy("mailing:mailing_list")

    def get_form_kwargs(self):
        kwargs = super().get_form_kwargs()
        kwargs["user"] = self.request.user
        return kwargs

    def form_valid(self, form):
        response = super().form_valid(form)
        invalidate_user_cache(self.request.user)
        return response


class MailingUpdateView(OwnerEditMixin, UpdateView):
    model = Mailing
    form_class = MailingForm
    template_name = "mailing/form.html"
    success_url = reverse_lazy("mailing:mailing_list")

    def get_form_kwargs(self):
        kwargs = super().get_form_kwargs()
        kwargs["user"] = self.request.user
        return kwargs

    def form_valid(self, form):
        response = super().form_valid(form)
        invalidate_user_cache(self.request.user)
        return response


class MailingDeleteView(OwnerEditMixin, DeleteView):
    model = Mailing
    template_name = "mailing/confirm_delete.html"
    success_url = reverse_lazy("mailing:mailing_list")

    def form_valid(self, form):
        response = super().form_valid(form)
        invalidate_user_cache(self.request.user)
        return response


class StatisticsView(LoginRequiredMixin, TemplateView):
    template_name = "mailing/statistics.html"

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context.update(get_user_report(self.request.user))
        return context


class ManagerUserListView(ManagerRequiredMixin, ListView):
    model = User
    template_name = "mailing/manager_users.html"
    context_object_name = "users"


class ManagerBlockUserView(ManagerRequiredMixin, View):
    def post(self, request, pk):
        user = get_object_or_404(User, pk=pk)
        if user == request.user:
            messages.error(request, "Нельзя заблокировать себя.")
        else:
            user.is_active = False
            user.save(update_fields=["is_active"])
            messages.success(request, f"Пользователь {user.email} заблокирован.")
        return redirect("mailing:manager_users")


class ManagerDisableMailingView(ManagerRequiredMixin, View):
    def post(self, request, pk):
        mailing = get_object_or_404(Mailing, pk=pk)
        mailing.is_enabled = False
        mailing.save(update_fields=["is_enabled"])
        if mailing.owner_id:
            invalidate_user_cache(mailing.owner)
        messages.success(request, f"Рассылка #{mailing.pk} отключена.")
        return redirect("mailing:mailing_detail", pk=pk)


def mailing_send(request, pk):
    if not request.user.is_authenticated:
        return redirect("users:login")
    mailing = get_owned_object(request.user, Mailing, pk)
    if request.method == "POST":
        if is_manager(request.user):
            messages.error(request, "Менеджер не может отправлять рассылки.")
        elif not mailing.is_enabled:
            messages.error(request, "Рассылка отключена менеджером.")
        elif not mailing.recipients.exists():
            messages.warning(request, "Сначала добавьте получателей.")
        else:
            result = send_mailing(mailing)
            if result is None:
                messages.error(
                    request,
                    "Отправка разрешена только между датой начала и датой окончания.",
                )
            else:
                ok, err = result
                messages.success(request, f"Готово. Успешно: {ok}, ошибок: {err}")
    return redirect("mailing:mailing_detail", pk=pk)
