# Уточнения для диплома: что заскриншотить и что объяснить

Файл для выпускной работы по проекту **сайт стоматологической клиники на Django**. Используйте как чек-лист: что показать на иллюстрациях и о чём написать в пояснительной записке / презентации.

---

## 1. Публичный сайт (обязательно)

Сделайте скриншот **полной страницы** (или видимой области + прокрутка по частям), желательно в **светлой** и **тёмной** теме хотя бы для главной.

| Что снять | URL (локально) | Что написать в дипломе (кратко) |
|-----------|----------------|----------------------------------|
| Главная страница | `/` | Назначение раздела, блоки (баннер, услуги, призыв к записи и т.д.), откуда данные (шаблон + контекст из представления). |
| Список услуг | `/services/` | Как формируется список из БД, связь с моделью услуги. |
| Карточка / деталь услуги (если есть отдельная страница) | по ссылкам со списка | Логика отображения одной сущности. |
| Список врачей | `/doctors/` | Список из БД, использование фото (Pillow/media). |
| Страница врача по **slug** | `/doctors/<slug>/` | Человекочитаемый URL, поле «О враче», зачем slug для SEO и удобства. |
| Редирект со старого URL (по желанию) | `/doctors/<число>/` | В тексте: **301** на канонический адрес — не дублировать контент в поиске. Скрин: DevTools → Network или описание без скрина. |
| Запись на приём | `/book/` | Форма, выбор врача/слотов, обращение к API (`/book/slots/`, `/book/doctors/`). |
| Успешная запись | `/book/success/` | Сценарий после отправки формы. |
| Контакты | `/contact/` | Форма обратной связи (если есть), реквизиты, карта — что реализовано. |
| Быстрая консультация (если используется) | `/consultation/quick/` | Назначение страницы. |
| Политика конфиденциальности | `/privacy/` | Соответствие требованиям к обработке ПДн, статический или редактируемый текст. |

**Шапка сайта:** отдельный скрин узкой ширины (мобильный вид или инструменты разработчика) — адаптив, меню, контакты в шапке, переключение темы.

---

## 2. Административная панель (обязательно)

| Что снять | Где | Что объяснить |
|-----------|-----|----------------|
| Вход в админку | `/admin/` | Встроенная админка Django, разграничение доступа (суперпользователь). |
| Список моделей / приложение `clinic` | админка | Какие сущности ведутся через админку (врачи, услуги, записи, настройки брендинга и т.д. — по факту ваших `models.py`). |
| Редактирование врача | изменение записи врача | Поля: ФИО, slug, фото, биография; связь с отображением на сайте. |
| Редактирование услуги | при наличии | Категории, описание, публикация. |
| Записи на приём (если модель в админке) | список заявок | Статусы, фильтрация, поиск — что настроено. |
| Настройки сайта / брендинг | если вынесено в модель `SiteBranding` или аналог | Откуда берутся телефон, адрес, слоган, ссылки в шапке. |

---

## 3. Техническая часть (желательно, часто требуют в методичках)

| Что заскриншотить или вставить | Что объяснить |
|--------------------------------|----------------|
| Структура каталогов проекта | IDE или `tree`: `config/`, `clinic/`, `static/clinic/`, `media/`, роль каждого. |
| Фрагмент `settings.py` | `INSTALLED_APPS`, `DATABASES`, статика/медиа, переменные из `.env` (без секретов — замазать ключи). |
| Маршруты | `config/urls.py` + `clinic/urls.py` — как собирается URLconf. |
| Модели | фрагмент `clinic/models.py` — поля, связи, `__str__`. |
| Представление + шаблон | один типичный view и соответствующий шаблон — связь запрос → контекст → HTML. |
| Тесты | терминал: `python manage.py test clinic` + зелёный результат; в тексте — что покрыто тестами. |
| Файл `.env.example` | какие переменные нужны для продакшена (`DEBUG`, `ALLOWED_HOSTS`, CSRF, почта). |

**Не печатайте в дипломе** реальные `SECRET_KEY`, пароли БД, пароли почты.

---

## 4. Деплой (если выкладывали на PythonAnywhere или др.)

| Скрин / артефакт | Пояснение |
|------------------|-----------|
| Вкладка Web на хостинге | Привязка домена, WSGI-файл к проекту. |
| Статика после `collectstatic` | Раздача `/static/`, при необходимости `/media/`. |
| Рабочий сайт в браузере | URL продакшена, совпадение функционала с локальной версией. |

Используйте инструкцию из репозитория: `deploy/pythonanywhere/README.txt`.

---

## 5. Диаграммы и схемы (текст диплома, не обязательно скрин)

Имеет смысл добавить (нарисовать в Visio / draw.io / Mermaid):

- **Use-case** — посетитель, администратор.
- **ER-диаграмма** или схема БД по моделям Django.
- **Схема развёртывания** — браузер → WSGI → Django → SQLite/БД.

---

## 6. Минимальный чек-лист «обязательно сделать перед сдачей»

- [ ] Главная + одна внутренняя страница (услуги или врачи) в двух темах.
- [ ] Страница врача с **slug** в адресной строке.
- [ ] Форма записи (`/book/`) и страница успеха.
- [ ] Админка: список врачей + форма редактирования одного врача.
- [ ] Скрин структуры проекта или оглавление с пояснением модулей.
- [ ] Результат прогона тестов или осознанное объяснение, почему тестов мало.
- [ ] Если был деплой — скрин рабочего сайта и кратко настройки хоста.

При необходимости преподаватель попросит **листинги кода** в приложении — ниже готовые вырезки; при изменении кода в репозитории обновите номера строк или переснимите листинг из IDE.

---

## 7. Вырезки кода для пояснения в пояснительной записке

К каждому фрагменту в тексте диплома добавьте **1–3 предложения**: что делает код, как связан с пользовательским сценарием или с БД.

> **Важно:** не вставляйте в работу реальные секреты (`SECRET_KEY`, пароли). В листингах из `settings.py` ниже ключ развёрнутого вида опущен — в дипломе можно так же заменить на комментарий «…».

### 7.1 Точка входа URL — проект `config`

Подключение встроенной админки, включение маршрутов приложения `clinic`, в режиме отладки — раздача загруженных файлов (`MEDIA`) и статики через `runserver`.

```python
# config/urls.py
from django.conf import settings
from django.conf.urls.static import static
from django.contrib import admin
from django.urls import include, path

urlpatterns = [
    path('admin/', admin.site.urls),
    path('', include('clinic.urls')),
]

if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
    from django.contrib.staticfiles.urls import staticfiles_urlpatterns

    urlpatterns += staticfiles_urlpatterns()
```

### 7.2 Маршруты приложения `clinic`

Имена маршрутов (`name=`) используются в шаблонах (`{% url 'clinic:index' %}`) и в `reverse()`. Обратите внимание на два шаблона URL для врача: редирект с числового `pk` и канонический путь по `slug` (в т.ч. кириллица — поэтому `<str:slug>`, а не встроенный `<slug:>`).

```python
# clinic/urls.py (фрагмент)
from django.urls import path
from . import views

app_name = 'clinic'

urlpatterns = [
    path('', views.index, name='index'),
    path('services/', views.service_list, name='service_list'),
    path('doctors/', views.doctor_list, name='doctor_list'),
    path('doctors/<int:pk>/', views.doctor_detail_redirect_from_pk, name='doctor_detail_legacy'),
    path('doctors/<str:slug>/', views.doctor_detail, name='doctor_detail'),
    path('book/', views.book_appointment, name='book'),
    path('book/slots/', views.booking_slots, name='booking_slots'),
    path('book/doctors/', views.booking_doctors, name='booking_doctors'),
    # … contact, privacy и др.
]
```

### 7.3 Регистрация приложения и шаблоны

Показывает, что `clinic` — полноценное приложение в `INSTALLED_APPS`, а HTML-шаблоны ищутся в каталоге приложения (`APP_DIRS: True`).

```python
# config/settings.py (фрагмент)
INSTALLED_APPS = [
    'django.contrib.admin',
    'django.contrib.auth',
    # …
    'django.contrib.staticfiles',
    'clinic',
]

ROOT_URLCONF = 'config.urls'

TEMPLATES = [
    {
        'BACKEND': 'django.template.backends.django.DjangoTemplates',
        'DIRS': [BASE_DIR / 'templates'],
        'APP_DIRS': True,
        'OPTIONS': {
            'context_processors': [
                'django.template.context_processors.request',
                'django.contrib.auth.context_processors.auth',
                # …
            ],
        },
    },
]
```

### 7.4 Модель врача: поля, slug, абсолютный URL

Связь с предметной областью (ФИО, фото, биография, активность). Метод `save()` обеспечивает уникальность `slug`; `get_absolute_url()` — единый способ построить ссылку на карточку врача в Python-коде.

```python
# clinic/models.py — класс Doctor (фрагмент)
class Doctor(models.Model):
    last_name = models.CharField('фамилия', max_length=100)
    first_name = models.CharField('имя', max_length=100)
    # … specialization, photo, bio …
    slug = models.SlugField(
        'адрес на сайте',
        max_length=120,
        unique=True,
        allow_unicode=True,
        blank=True,
    )

    def save(self, *args, **kwargs) -> None:
        if not self.slug:
            self.slug = self._slug_base_from_names()
        base = self.slug
        n = 0
        while Doctor.objects.filter(slug=self.slug).exclude(pk=self.pk).exists():
            n += 1
            suffix = f'-{n}'
            root = base[: 120 - len(suffix)]
            self.slug = f'{root}{suffix}'
        super().save(*args, **kwargs)

    def get_absolute_url(self) -> str:
        from django.urls import reverse
        return reverse('clinic:doctor_detail', kwargs={'slug': self.slug})
```

### 7.5 Модель записи на приём и индекс БД

Перечисление статусов через `TextChoices`, связи `ForeignKey` на врача и услугу, индекс по полям запросов расписания.

```python
# clinic/models.py — класс Appointment (фрагмент)
class Appointment(models.Model):
    class Status(models.TextChoices):
        SCHEDULED = 'scheduled', 'запланирован'
        CONFIRMED = 'confirmed', 'подтверждён'
        # …

    doctor = models.ForeignKey(Doctor, on_delete=models.CASCADE, related_name='appointments')
    service = models.ForeignKey(Service, on_delete=models.PROTECT, related_name='appointments')
    patient_name = models.CharField('пациент', max_length=200)
    starts_at = models.DateTimeField('дата и время приёма')
    status = models.CharField(max_length=20, choices=Status.choices, default=Status.SCHEDULED)

    class Meta:
        indexes = [
            models.Index(fields=['doctor', 'starts_at'], name='appt_doctor_starts_idx'),
        ]
```

### 7.6 Представление главной страницы

Запрос к нескольким сущностям ORM, передача словаря контекста в шаблон `clinic/index.html`.

```python
# clinic/views.py — фрагмент index()
def index(request):
    hero_slides = list(
        HeroSlide.objects.filter(is_active=True).order_by('sort_order', 'pk')
    )
    branding = SiteBranding.load()
    preview_doctors = list(
        Doctor.objects.filter(is_active=True)
        .prefetch_related('branches')
        .order_by('last_name', 'first_name', 'patronymic')[:8]
    )
    return render(
        request,
        'clinic/index.html',
        {
            'services_count': Service.objects.filter(is_active=True).count(),
            'doctors_count': Doctor.objects.filter(is_active=True).count(),
            'hero_slides': hero_slides,
            'branding': branding,
            'preview_doctors': preview_doctors,
        },
    )
```

### 7.7 Редирект со старого URL и страница врача

Постоянный редирект **301** со старого числового идентификатора на канонический `slug`; детальная страница — `get_object_or_404` по активному врачу.

```python
# clinic/views.py
def doctor_detail_redirect_from_pk(request, pk: int):
    doctor = get_object_or_404(
        Doctor.objects.filter(is_active=True).only('slug'),
        pk=pk,
    )
    return redirect('clinic:doctor_detail', slug=doctor.slug, permanent=True)


def doctor_detail(request, slug: str):
    doctor = get_object_or_404(
        Doctor.objects.filter(is_active=True).prefetch_related('branches'),
        slug=slug,
    )
    return render(request, 'clinic/doctor_detail.html', {'doctor': doctor})
```

### 7.8 Запись на приём: форма и JSON для слотов

GET/POST обработка формы; отдельное представление отдаёт JSON для фронтенда (выбор времени без перезагрузки страницы).

```python
# clinic/views.py (фрагменты)
def book_appointment(request):
    ctx = {
        'booking_slots_url': reverse('clinic:booking_slots'),
        'booking_doctors_url': reverse('clinic:booking_doctors'),
    }
    if request.method == 'POST':
        form = AppointmentBookingForm(request.POST)
        if form.is_valid():
            form.save()
            return redirect('clinic:booking_success')
    # … GET: initial из query-параметров doctor / service …
    ctx['form'] = form
    return render(request, 'clinic/book.html', ctx)


def booking_slots(request):
    doctor_id = request.GET.get('doctor')
    service_id = request.GET.get('service')
    date_str = request.GET.get('date')
    if doctor_id in (None, '') or service_id in (None, '') or date_str in (None, ''):
        return JsonResponse({'slots': []}, status=400)
    # … валидация, проверка doctor_allowed_for_service …
    slots = slot_values_for_json(doctor, service, day)
    return JsonResponse({'slots': slots})
```

### 7.9 Регистрация модели в админке

Декоратор `@admin.register` связывает модель с классом админки; `list_display` задаёт колонки списка.

```python
# clinic/admin.py (фрагмент)
@admin.register(Doctor)
class DoctorAdmin(ClinicModelAdmin):
    list_display = (
        'last_name',
        'first_name',
        'patronymic',
        'slug',
        'photo_thumb',
        'specialization',
        'years_experience',
        'phone',
        'is_active',
    )
    list_filter = ('is_active',)
    search_fields = ('last_name', 'first_name', 'patronymic', 'specialization')
```

### 7.10 Базовый шаблон: статика и тема оформления

Показывает связь шаблонов Django с файлами `static/clinic/`, ранний скрипт темы (светлая/тёмная) до отрисовки страницы.

```django
{# clinic/templates/clinic/base.html (фрагмент) #}
{% load static %}
<!DOCTYPE html>
<html lang="ru">
<head>
    <meta charset="utf-8">
    <meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
    <title>{% block title %}{{ site_branding.display_site_name }}{% endblock %}</title>
    <script>
    (function () {
        try {
            var k = 'clinic-theme';
            var s = localStorage.getItem(k);
            var prefersDark = window.matchMedia && window.matchMedia('(prefers-color-scheme: dark)').matches;
            var theme = s || (prefersDark ? 'dark' : 'light');
            if (theme === 'dark') document.documentElement.setAttribute('data-theme', 'dark');
        } catch (e) {}
    })();
    </script>
    <link rel="stylesheet" href="{% static 'clinic/style.css' %}">
</head>
```

### 7.11 Пример команды для приложения к диплому (тесты)

```text
python manage.py test clinic
```

Кратко опишите, какие модули тестируются и что означает успешный выход (отсутствие падений, покрытие критичных сценариев).

---

*Файл составлен по `README.md` и исходникам проекта; при добавлении новых разделов сайта дополните таблицы и при необходимости раздел 7.*
