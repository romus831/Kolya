# Сайт стоматологической клиники (Django 6)

Учебный проект: публичный сайт (услуги, врачи, запись на приём, контакты), админка Django, тёмная/светлая тема, выкладка на PythonAnywhere.

## Стек

- Python 3.12+, Django 6.x
- SQLite (по умолчанию), Pillow (фото врачей)
- Шаблоны + статика в `static/clinic/`

## Быстрый старт (локально)

```bash
python -m venv .venv
.venv\Scripts\activate   # Windows
# source .venv/bin/activate  # Linux/macOS

pip install -r requirements.txt
copy .env.example .env     # при необходимости отредактируйте .env
python manage.py migrate
python manage.py createsuperuser
python manage.py runserver
```

Откройте http://127.0.0.1:8000/ — админка: http://127.0.0.1:8000/admin/

## Переменные окружения

См. [.env.example](.env.example): `DJANGO_SECRET_KEY`, `DJANGO_DEBUG`, `DJANGO_ALLOWED_HOSTS`, `DJANGO_CSRF_TRUSTED_ORIGINS`, почта (`EMAIL_*`), тексты контактов.

В продакшене (`DEBUG=0`) обязательны безопасный `SECRET_KEY` и настройки хостов/CSRF.

## Тесты

```bash
python manage.py test clinic
```

## Деплой

Пошаговая инструкция для PythonAnywhere: [deploy/pythonanywhere/README.txt](deploy/pythonanywhere/README.txt) (виртуальное окружение, WSGI, `collectstatic`, раздача `/static/` и `/media/`).

## Структура

| Путь | Назначение |
|------|------------|
| `config/` | настройки проекта (`settings.py`, `urls.py`) |
| `clinic/` | приложение: модели, представления, шаблоны, тесты |
| `static/clinic/` | CSS, JS, иконки |
| `media/` | загружаемые файлы (фото врачей) |

Страница политики обработки персональных данных: `/privacy/`.

Карточка врача: один шаблон и данные из БД; адрес `/doctors/<slug>/`, где **slug** — человекочитаемый идентификатор записи (генерируется из фамилии и имени, правится в админке). Старый адрес `/doctors/<число>/` (id в БД) отдаёт **301** на канонический URL. Текст на странице — поле **«О враче»** в админке (`Doctor.bio`); пустое поле даёт короткую подпись в шаблоне. Запись: `/book/?doctor=<id>` (id врача для формы и API слотов).
