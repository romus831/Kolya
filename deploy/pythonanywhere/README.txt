Запуск Kolya на PythonAnywhere (Django 6)
========================================

Нужен интерпретатор Python 3.12+ (требование Django 6). На вкладке Web в консоли
«Start a new console» выбери версию 3.12, если доступна.

1) Виртуальное окружение (в Bash на PythonAnywhere)
   cd ~
   git clone git@github.com:romus831/Kolya.git
   cd Kolya
   python3.12 -m venv ~/.virtualenvs/kolya
   source ~/.virtualenvs/kolya/bin/activate
   pip install --upgrade pip
   pip install -r requirements.txt

2) Переменные окружения
   В каталоге Kolya создай файл .env (он не в git):
   DJANGO_DEBUG=0
   DJANGO_SECRET_KEY=<длинная случайная строка>
   DJANGO_ALLOWED_HOSTS=ТВОЙ_USERNAME.pythonanywhere.com
   DJANGO_CSRF_TRUSTED_ORIGINS=https://ТВОЙ_USERNAME.pythonanywhere.com

   Подставь свой username с сайта pythonanywhere.com вместо ТВОЙ_USERNAME.

3) База и суперпользователь
   cd ~/Kolya
   source ~/.virtualenvs/kolya/bin/activate
   python manage.py migrate
   python manage.py collectstatic --noinput
   python manage.py createsuperuser

4) Вкладка Web → Add a new web app → Manual configuration → Python 3.12
   • Source code: /home/ТВОЙ_USERNAME/Kolya
   • Working directory: /home/ТВОЙ_USERNAME/Kolya
   • Virtualenv: /home/ТВОЙ_USERNAME/.virtualenvs/kolya

5) WSGI configuration file
   Открой файл WSGI (ссылка на странице Web), удали содержимое по умолчанию
   и вставь код из wsgi_for_web_tab.py этого каталога, заменив USERNAME на свой.

6) Static files (на той же странице Web)
   URL: /static/  → Directory: /home/ТВОЙ_USERNAME/Kolya/staticfiles
   URL: /media/   → Directory: /home/ТВОЙ_USERNAME/Kolya/media

7) Зелёная кнопка Reload

Сайт: https://ТВОЙ_USERNAME.pythonanywhere.com/
Админка: https://ТВОЙ_USERNAME.pythonanywhere.com/admin/

После git pull на сервере снова: migrate (если есть миграции), collectstatic, Reload.

Почта и обращения клиентов
-------------------------
Страница /contact/ сохраняет сообщения в админке («Обращения клиентов»). Чтобы
письма уходили на email, в .env задайте EMAIL_HOST и связанные переменные
(см. .env.example). На бесплатном PythonAnywhere исходящий SMTP часто ограничен —
можно работать только через админку; для своего SMTP смотрите справку PA.
