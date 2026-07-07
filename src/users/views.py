from django.conf import settings
from django.contrib import messages
from django.contrib.auth.views import (
    LoginView,
    LogoutView,
    PasswordResetCompleteView,
    PasswordResetConfirmView,
    PasswordResetDoneView,
    PasswordResetView,
)
from django.core.mail import send_mail
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse, reverse_lazy
from django.views import View
from django.views.generic import FormView

from users.forms import UserLoginForm, UserPasswordResetForm, UserRegisterForm
from users.models import User


class RegisterView(FormView):
    template_name = "users/register.html"
    form_class = UserRegisterForm
    success_url = reverse_lazy("users:verify_sent")

    def dispatch(self, request, *args, **kwargs):
        if request.user.is_authenticated:
            return redirect("mailing:home")
        return super().dispatch(request, *args, **kwargs)

    def form_valid(self, form):
        user = form.save()
        self.send_verification_email(user)
        messages.success(self.request, "Проверьте почту и подтвердите email.")
        return super().form_valid(form)

    def send_verification_email(self, user):
        link = self.request.build_absolute_uri(
            reverse("users:verify_email", kwargs={"token": user.verification_token})
        )
        send_mail(
            "Подтверждение регистрации",
            f"Перейдите по ссылке для подтверждения: {link}",
            settings.DEFAULT_FROM_EMAIL,
            [user.email],
            fail_silently=False,
        )


def verify_sent(request):
    return render(request, "users/verify_sent.html")


class VerifyEmailView(View):
    def get(self, request, token):
        user = get_object_or_404(User, verification_token=token)
        user.is_verified = True
        user.is_active = True
        user.save(update_fields=["is_verified", "is_active"])
        messages.success(request, "Email подтверждён. Теперь можно войти.")
        return redirect("users:login")


class UserLoginView(LoginView):
    template_name = "users/login.html"
    authentication_form = UserLoginForm
    redirect_authenticated_user = True

    def get_success_url(self):
        return reverse_lazy("mailing:home")


class UserLogoutView(LogoutView):
    next_page = reverse_lazy("mailing:home")


class UserPasswordResetView(PasswordResetView):
    template_name = "users/password_reset.html"
    email_template_name = "users/password_reset_email.txt"
    form_class = UserPasswordResetForm
    success_url = reverse_lazy("users:password_reset_done")


class UserPasswordResetDoneView(PasswordResetDoneView):
    template_name = "users/password_reset_done.html"


class UserPasswordResetConfirmView(PasswordResetConfirmView):
    template_name = "users/password_reset_confirm.html"
    success_url = reverse_lazy("users:password_reset_complete")


class UserPasswordResetCompleteView(PasswordResetCompleteView):
    template_name = "users/password_reset_complete.html"
