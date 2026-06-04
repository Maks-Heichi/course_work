# Рассылка на Django

## Как запустить (через виртуальное окружение)

```bash
cd PycharmProjects/course_work

python -m venv venv
venv\Scripts\activate

pip install -r requirements.txt
python manage.py migrate
python manage.py runserver
```

Сайт: http://127.0.0.1:8000/

Тесты:

```bash
python manage.py test tests
```

Отправка рассылки из терминала:

```bash
python manage.py send_mailing 1
```

## Файлы проекта

- **manage.py** — запуск команд Django
- **requirements.txt** — библиотеки и версии
- **README.md** — эта инструкция
- **db.sqlite3** — база данных (в корне, после migrate)

**tests/** — автотесты

- **tests/test_models.py** — модели
- **tests/test_views.py** — страницы и отправка
- **tests/test_forms.py** — формы
- **tests/test_send_mailing_command.py** — команда send_mailing

**src/** — весь рабочий код проекта

- **src/config/settings.py** — настройки сайта
- **src/config/urls.py** — главные ссылки
- **src/config/wsgi.py** — запуск на сервере
- **src/config/asgi.py** — асинхронный запуск

- **src/mailing/models.py** — таблицы в базе
- **src/mailing/views.py** — страницы и отправка писем
- **src/mailing/forms.py** — формы на сайте
- **src/mailing/urls.py** — адреса страниц
- **src/mailing/admin.py** — админка Django
- **src/mailing/apps.py** — подключение приложения

- **src/mailing/management/commands/send_mailing.py** — отправка из терминала

- **src/mailing/migrations/0001_initial.py** — создание таблиц в БД

- **src/mailing/templates/mailing/base.html** — шапка и меню
- **src/mailing/templates/mailing/home.html** — главная
- **src/mailing/templates/mailing/form.html** — форма добавления/изменения
- **src/mailing/templates/mailing/confirm_delete.html** — удаление
- **src/mailing/templates/mailing/client_list.html** — список клиентов
- **src/mailing/templates/mailing/client_detail.html** — один клиент
- **src/mailing/templates/mailing/message_list.html** — список сообщений
- **src/mailing/templates/mailing/message_detail.html** — одно сообщение
- **src/mailing/templates/mailing/mailing_list.html** — список рассылок
- **src/mailing/templates/mailing/mailing_detail.html** — рассылка и кнопка «Отправить»
