"""Страницы сайта и отправка рассылок."""

from django.conf import settings
from django.contrib import messages
from django.core.mail import send_mail
from django.shortcuts import get_object_or_404, redirect, render

from mailing.forms import ClientForm, MailingForm, MessageForm
from mailing.models import Client, Mailing, MailingAttempt, Message


def send_mailing(mailing):
    """Отправка письма каждому получателю."""
    ok = 0
    err = 0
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
            MailingAttempt.objects.create(
                mailing=mailing,
                status="Успешно",
                server_response="Отправлено",
            )
            ok += 1
        except Exception as e:
            MailingAttempt.objects.create(
                mailing=mailing,
                status="Не успешно",
                server_response=str(e),
            )
            err += 1

    mailing.update_status()
    return ok, err


def home(request):
    return render(
        request,
        "mailing/home.html",
        {
            "total_mailings": Mailing.objects.count(),
            "active_mailings": Mailing.objects.filter(status="Запущена").count(),
            "unique_recipients": Client.objects.count(),
        },
    )


def client_list(request):
    clients = Client.objects.all()
    return render(request, "mailing/client_list.html", {"clients": clients})


def client_detail(request, pk):
    client = get_object_or_404(Client, pk=pk)
    return render(request, "mailing/client_detail.html", {"client": client})


def client_create(request):
    if request.method == "POST":
        form = ClientForm(request.POST)
        if form.is_valid():
            form.save()
            return redirect("mailing:client_list")
    else:
        form = ClientForm()
    return render(request, "mailing/form.html", {"form": form})


def client_update(request, pk):
    client = get_object_or_404(Client, pk=pk)
    if request.method == "POST":
        form = ClientForm(request.POST, instance=client)
        if form.is_valid():
            form.save()
            return redirect("mailing:client_list")
    else:
        form = ClientForm(instance=client)
    return render(request, "mailing/form.html", {"form": form})


def client_delete(request, pk):
    client = get_object_or_404(Client, pk=pk)
    if request.method == "POST":
        client.delete()
        return redirect("mailing:client_list")
    return render(request, "mailing/confirm_delete.html", {"object": client})


def message_list(request):
    messages_list = Message.objects.all()
    return render(request, "mailing/message_list.html", {"messages_list": messages_list})


def message_detail(request, pk):
    message_obj = get_object_or_404(Message, pk=pk)
    return render(request, "mailing/message_detail.html", {"message_obj": message_obj})


def message_create(request):
    if request.method == "POST":
        form = MessageForm(request.POST)
        if form.is_valid():
            form.save()
            return redirect("mailing:message_list")
    else:
        form = MessageForm()
    return render(request, "mailing/form.html", {"form": form})


def message_update(request, pk):
    message_obj = get_object_or_404(Message, pk=pk)
    if request.method == "POST":
        form = MessageForm(request.POST, instance=message_obj)
        if form.is_valid():
            form.save()
            return redirect("mailing:message_list")
    else:
        form = MessageForm(instance=message_obj)
    return render(request, "mailing/form.html", {"form": form})


def message_delete(request, pk):
    message_obj = get_object_or_404(Message, pk=pk)
    if request.method == "POST":
        message_obj.delete()
        return redirect("mailing:message_list")
    return render(request, "mailing/confirm_delete.html", {"object": message_obj})


def mailing_list(request):
    mailings = Mailing.objects.all()
    return render(request, "mailing/mailing_list.html", {"mailings": mailings})


def mailing_detail(request, pk):
    mailing = get_object_or_404(Mailing, pk=pk)
    attempts = MailingAttempt.objects.filter(mailing=mailing)
    return render(request, "mailing/mailing_detail.html", {"mailing": mailing, "attempts": attempts})


def mailing_create(request):
    if request.method == "POST":
        form = MailingForm(request.POST)
        if form.is_valid():
            mailing = form.save(commit=False)
            mailing.save()
            form.save_m2m()
            return redirect("mailing:mailing_list")
    else:
        form = MailingForm()
    return render(request, "mailing/form.html", {"form": form})


def mailing_update(request, pk):
    mailing = get_object_or_404(Mailing, pk=pk)
    if request.method == "POST":
        form = MailingForm(request.POST, instance=mailing)
        if form.is_valid():
            mailing = form.save(commit=False)
            mailing.save()
            form.save_m2m()
            return redirect("mailing:mailing_list")
    else:
        form = MailingForm(instance=mailing)
    return render(request, "mailing/form.html", {"form": form})


def mailing_delete(request, pk):
    mailing = get_object_or_404(Mailing, pk=pk)
    if request.method == "POST":
        mailing.delete()
        return redirect("mailing:mailing_list")
    return render(request, "mailing/confirm_delete.html", {"object": mailing})


def mailing_send(request, pk):
    mailing = get_object_or_404(Mailing, pk=pk)
    if request.method == "POST":
        if not mailing.recipients.exists():
            messages.warning(request, "Сначала добавьте получателей.")
        else:
            ok, err = send_mailing(mailing)
            messages.success(request, f"Готово. Успешно: {ok}, ошибок: {err}")
    return redirect("mailing:mailing_detail", pk=pk)
