# Рассылка на Django

Сервис управления рассылками: клиенты, сообщения, рассылки, отправка писем, учёт попыток, главная со статистикой.

## База PostgreSQL (pgAdmin4)

1. Запусти PostgreSQL.
2. В pgAdmin4: **Databases** → **Create** → **Database** → имя `course_work` → **Save**.
3. В корне проекта:
   ```bash
   copy .env.example .env
   ```
4. В `.env` укажи `DB_PASSWORD` (пароль пользователя `postgres`).

Таблицы создаёт Django: `python manage.py migrate`. В pgAdmin4: **course_work → Schemas → public → Tables**.

## Как запустить

```bash
cd PycharmProjects/course_work

python -m venv venv
venv\Scripts\activate

pip install -r requirements.txt
python manage.py migrate
python manage.py runserver
```

Сайт: http://127.0.0.1:8000/

Тесты: `python manage.py test tests`

Отправка из терминала: `python manage.py send_mailing 1` (номер рассылки свой)

## Файлы проекта

- **manage.py** — команды Django
- **requirements.txt** — зависимости (Django, PostgreSQL)
- **.env.example** — пример настроек БД
- **.env** — пароль БД (только у себя, в Git не попадает)

**src/config/settings.py** — настройки, подключение к PostgreSQL  
**src/config/urls.py** — главные адреса  
**src/config/wsgi.py** — запуск на сервере  
**src/config/asgi.py** — асинхронный запуск  

**src/mailing/models.py** — модели (клиент, сообщение, рассылка, попытка)  
**src/mailing/views.py** — страницы и отправка писем  
**src/mailing/forms.py** — формы  
**src/mailing/urls.py** — адреса страниц  
**src/mailing/admin.py** — админка Django  
**src/mailing/apps.py** — приложение  
**src/mailing/migrations/0001_initial.py** — таблицы в БД  
**src/mailing/management/commands/send_mailing.py** — отправка из терминала  

**src/mailing/templates/mailing/base.html** — меню и шапка  
**src/mailing/templates/mailing/home.html** — главная (статистика)  
**src/mailing/templates/mailing/form.html** — форма добавления/изменения  
**src/mailing/templates/mailing/confirm_delete.html** — удаление  
**src/mailing/templates/mailing/client_list.html** — список клиентов  
**src/mailing/templates/mailing/client_detail.html** — один клиент  
**src/mailing/templates/mailing/message_list.html** — список сообщений  
**src/mailing/templates/mailing/message_detail.html** — одно сообщение  
**src/mailing/templates/mailing/mailing_list.html** — список рассылок  
**src/mailing/templates/mailing/mailing_detail.html** — рассылка и кнопка «Отправить»  

**tests/** — автотесты (models, views, forms, команда)
