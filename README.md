# Рассылка на Django

Сервис управления рассылками: клиенты, сообщения, рассылки, отправка писем, учёт попыток, главная со статистикой, пользователи, роли менеджера, кеширование.

## База PostgreSQL (pgAdmin4)

1. Запусти PostgreSQL.
2. В pgAdmin4: **Databases** → **Create** → **Database** → имя `course_work` → **Save**.
3. В корне проекта:
   ```bash
   copy .env.example .env
   ```
4. В `.env` укажи `DB_PASSWORD` (пароль пользователя `postgres`), `REDIS_URL`, при необходимости почту (`EMAIL_HOST_USER`, `EMAIL_HOST_PASSWORD`).

Таблицы создаёт Django: `python manage.py migrate`. В pgAdmin4: **course_work → Schemas → public → Tables**.

## Как запустить

```bash
cd PycharmProjects/course_work

python -m venv venv
venv\Scripts\activate

pip install -r requirements.txt
python manage.py migrate
python manage.py create_manager_group
python manage.py createsuperuser
python manage.py runserver
```

Перед запуском включи **Redis** на `127.0.0.1:6379` (нужен для кеша на главной и в статистике).

Сайт: http://127.0.0.1:8000/

Тесты: `python manage.py test tests`

Отправка из терминала: `python manage.py send_mailing 1` (номер рассылки свой)

## Почта

Чтобы письма уходили на почтовые ящики (регистрация, сброс пароля, рассылки клиентам), в `.env` укажи:

```
EMAIL_HOST_USER=твоя_почта@example.com
EMAIL_HOST_PASSWORD=пароль_приложения
```

**От кого** — ящик в `EMAIL_HOST_USER` (SMTP Яндекса).  
**Кому** — любой email: Gmail, Mail.ru, Yandex и т.д. (у клиента в рассылке или при регистрации).

Пароль приложения для Яндекса: id.yandex.ru → Безопасность → Пароли приложений.

Если `EMAIL_HOST_USER` не задан — письма выводятся в консоль `runserver`.

## Файлы проекта

- **manage.py** — команды Django
- **requirements.txt** — зависимости (Django, PostgreSQL, Redis)
- **.env.example** — пример настроек БД и Redis
- **.env** — пароль БД (только у себя, в Git не попадает)

**src/config/settings.py** — настройки, PostgreSQL, Redis, пользователи  
**src/config/urls.py** — главные адреса  
**src/config/wsgi.py** — запуск на сервере  
**src/config/asgi.py** — асинхронный запуск  

**src/mailing/models.py** — модели (клиент, сообщение, рассылка, попытка)  
**src/mailing/views.py** — страницы, отправка, статистика, менеджер  
**src/mailing/forms.py** — формы  
**src/mailing/urls.py** — адреса страниц  
**src/mailing/admin.py** — админка Django  
**src/mailing/apps.py** — приложение  
**src/mailing/services.py** — отправка рассылок и `bulk_create` попыток  
**src/mailing/cache_services.py** — кеш статистики (Redis)  
**src/mailing/mixins.py** — доступ только к своим объектам  
**src/mailing/permissions.py** — проверка роли менеджера  
**src/mailing/migrations/0001_initial.py** — первые таблицы  
**src/mailing/migrations/0002_client_owner_mailing_is_enabled_mailing_owner_and_more.py** — владелец, отключение рассылок  
**src/mailing/migrations/0003_client_email_unique_per_owner.py** — email клиента у владельца  
**src/mailing/management/commands/send_mailing.py** — отправка из терминала  
**src/mailing/management/commands/create_manager_group.py** — группа «Менеджеры»  

**src/mailing/templates/mailing/base.html** — меню и шапка  
**src/mailing/templates/mailing/home.html** — главная (статистика)  
**src/mailing/templates/mailing/statistics.html** — отчёт по попыткам  
**src/mailing/templates/mailing/manager_users.html** — пользователи (менеджер)  
**src/mailing/templates/mailing/form.html** — форма добавления/изменения  
**src/mailing/templates/mailing/confirm_delete.html** — удаление  
**src/mailing/templates/mailing/client_list.html** — список клиентов  
**src/mailing/templates/mailing/client_detail.html** — один клиент  
**src/mailing/templates/mailing/message_list.html** — список сообщений  
**src/mailing/templates/mailing/message_detail.html** — одно сообщение  
**src/mailing/templates/mailing/mailing_list.html** — список рассылок  
**src/mailing/templates/mailing/mailing_detail.html** — рассылка и кнопка «Отправить»  

**src/users/models.py** — пользователь (вход по email)  
**src/users/views.py** — регистрация, вход, подтверждение email, сброс пароля  
**src/users/forms.py** — формы пользователя  
**src/users/urls.py** — адреса входа и регистрации  
**src/users/admin.py** — пользователи в админке  
**src/users/templates/users/** — шаблоны входа, регистрации, сброса пароля  

**tests/** — автотесты (models, views, forms, users, cache, команда)
