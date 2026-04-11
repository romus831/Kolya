from django.core.exceptions import ValidationError
from django.db import models
from django.utils.text import slugify


class ServiceBranch(models.Model):
    """Направление стоматологии (имплантация, терапия и т.д.)."""

    name = models.CharField('название', max_length=120)
    slug = models.SlugField('код', max_length=64, unique=True)
    sort_order = models.PositiveSmallIntegerField('порядок', default=0)
    is_active = models.BooleanField('активно', default=True)

    class Meta:
        verbose_name = 'ветка / направление'
        verbose_name_plural = 'ветки (направления)'
        ordering = ['sort_order', 'name']

    def __str__(self) -> str:
        return self.name


class Service(models.Model):
    """Стоматологическая услуга (лечение, гигиена, ортодонтия и т.д.)."""

    name = models.CharField('название', max_length=200)
    description = models.TextField('описание', blank=True)
    price = models.DecimalField('цена', max_digits=10, decimal_places=2)
    duration_minutes = models.PositiveSmallIntegerField(
        'длительность, мин',
        default=30,
        help_text='Плановая длительность приёма в минутах.',
    )
    is_active = models.BooleanField('активна', default=True)
    branch = models.ForeignKey(
        ServiceBranch,
        on_delete=models.SET_NULL,
        related_name='services',
        verbose_name='направление',
        blank=True,
        null=True,
        help_text='Если не указано — запись к любому врачу. Иначе — только к врачам этого направления (или без привязки к веткам).',
    )

    class Meta:
        verbose_name = 'услуга'
        verbose_name_plural = 'услуги'
        ordering = ['name']

    def __str__(self) -> str:
        return self.name


class Doctor(models.Model):
    """Врач клиники."""

    last_name = models.CharField('фамилия', max_length=100)
    first_name = models.CharField('имя', max_length=100)
    patronymic = models.CharField('отчество', max_length=100, blank=True)
    specialization = models.CharField(
        'специализация',
        max_length=200,
        blank=True,
        help_text='Например: терапевт, хирург, ортодонт.',
    )
    license_number = models.CharField('номер лицензии', max_length=50, blank=True)
    phone = models.CharField('телефон', max_length=20, blank=True)
    photo = models.ImageField(
        'фото',
        upload_to='doctors/',
        blank=True,
        null=True,
    )
    years_experience = models.PositiveSmallIntegerField(
        'стаж, лет',
        blank=True,
        null=True,
        help_text='Если указать — на карточке врача покажется блок «лет опыта».',
    )
    is_active = models.BooleanField('принимает пациентов', default=True)
    branches = models.ManyToManyField(
        ServiceBranch,
        blank=True,
        related_name='doctors',
        verbose_name='направления',
        help_text='Пусто — врач доступен для любых услуг. Иначе — только для услуг с совпадающим направлением.',
    )
    bio = models.TextField(
        'о враче',
        blank=True,
        help_text='Текст для страницы врача: опыт, роль в клинике, подход к пациентам. Если пусто — на сайте покажется краткая подпись по специализации.',
    )
    slug = models.SlugField(
        'адрес на сайте',
        max_length=120,
        unique=True,
        allow_unicode=True,
        blank=True,
        help_text='Часть URL карточки (/doctors/…/). Генерируется из ФИО; при коллизии добавляется суффикс.',
    )

    class Meta:
        verbose_name = 'врач'
        verbose_name_plural = 'врачи'
        ordering = ['last_name', 'first_name', 'patronymic']

    def __str__(self) -> str:
        return self.get_full_name()

    def get_full_name(self) -> str:
        parts = [self.last_name, self.first_name]
        if self.patronymic:
            parts.append(self.patronymic)
        return ' '.join(p for p in parts if p).strip()

    def _slug_base_from_names(self) -> str:
        parts = [self.last_name, self.first_name]
        if self.patronymic:
            parts.append(self.patronymic)
        raw = '-'.join(p for p in parts if p).strip('-')
        s = slugify(raw, allow_unicode=True).strip('-')
        if s:
            return s[:120]
        return 'doctor'

    def save(self, *args, **kwargs) -> None:
        if not self.slug:
            self.slug = self._slug_base_from_names()
        base = self.slug
        n = 0
        while (
            Doctor.objects.filter(slug=self.slug)
            .exclude(pk=self.pk)
            .exists()
        ):
            n += 1
            suffix = f'-{n}'
            root = base[: 120 - len(suffix)]
            self.slug = f'{root}{suffix}'
        super().save(*args, **kwargs)

    def get_absolute_url(self) -> str:
        from django.urls import reverse

        return reverse('clinic:doctor_detail', kwargs={'slug': self.slug})


class Appointment(models.Model):
    """Запись пациента на приём."""

    class Status(models.TextChoices):
        SCHEDULED = 'scheduled', 'запланирован'
        CONFIRMED = 'confirmed', 'подтверждён'
        COMPLETED = 'completed', 'завершён'
        CANCELLED = 'cancelled', 'отменён'
        NO_SHOW = 'no_show', 'не явился'

    doctor = models.ForeignKey(
        Doctor,
        on_delete=models.CASCADE,
        related_name='appointments',
        verbose_name='врач',
    )
    service = models.ForeignKey(
        Service,
        on_delete=models.PROTECT,
        related_name='appointments',
        verbose_name='услуга',
    )
    patient_name = models.CharField('пациент', max_length=200)
    patient_phone = models.CharField('телефон пациента', max_length=20)
    starts_at = models.DateTimeField(
        'дата и время приёма',
        help_text='Время, на которое клиент записался (сайт или админка).',
    )
    status = models.CharField(
        'статус',
        max_length=20,
        choices=Status.choices,
        default=Status.SCHEDULED,
    )
    notes = models.TextField('комментарий', blank=True)
    created_at = models.DateTimeField('создана', auto_now_add=True)

    class Meta:
        verbose_name = 'запись'
        verbose_name_plural = 'записи'
        ordering = ['-starts_at']
        indexes = [
            models.Index(fields=['doctor', 'starts_at'], name='appt_doctor_starts_idx'),
        ]

    def __str__(self) -> str:
        return f'{self.patient_name} — {self.starts_at:%d.%m.%Y %H:%M}'


class ContactMessage(models.Model):
    """Обращение клиента с формы «Контакты» на сайте."""

    name = models.CharField('имя', max_length=200)
    phone = models.CharField('телефон', max_length=30)
    email = models.EmailField('email', blank=True)
    message = models.TextField('сообщение')
    is_handled = models.BooleanField('обработано', default=False)
    created_at = models.DateTimeField('получено', auto_now_add=True)

    class Meta:
        verbose_name = 'обращение клиента'
        verbose_name_plural = 'обращения клиентов'
        ordering = ['-created_at']

    def __str__(self) -> str:
        return f'{self.name} — {self.created_at:%d.%m.%Y %H:%M}'


class SiteBranding(models.Model):
    """Единственная запись: брендинг, шапка сайта, цифры для главной."""

    years_experience = models.PositiveSmallIntegerField('лет опыта', default=15)
    patients_hint = models.CharField(
        'подпись к пациентам',
        max_length=120,
        blank=True,
        help_text='Например: 10 000+ довольных пациентов',
    )
    tagline = models.CharField(
        'слоган под логотипом',
        max_length=200,
        blank=True,
    )
    city = models.CharField('город (верхняя строка)', max_length=120, blank=True)
    address_line = models.CharField('адрес', max_length=240, blank=True)
    phone_display = models.CharField(
        'телефон (как показать)',
        max_length=80,
        blank=True,
        help_text='Например: +7 423 2-790-522',
    )
    phone_e164 = models.CharField(
        'телефон для звонка (tel:)',
        max_length=40,
        blank=True,
        help_text='Цифры и +, например +74232790522 — для ссылки tel:',
    )
    callback_label = models.CharField(
        'текст «заказать звонок»',
        max_length=80,
        blank=True,
    )
    callback_url = models.CharField(
        'ссылка «заказать звонок»',
        max_length=500,
        blank=True,
        help_text='Путь на сайте или полный URL',
    )
    hours_line = models.CharField('режим работы', max_length=120, blank=True)
    email = models.CharField('email (текст)', max_length=120, blank=True)
    site_name = models.CharField(
        'название в шапке',
        max_length=120,
        blank=True,
        help_text='Если пусто — «Стоматология».',
    )
    logo = models.ImageField(
        'логотип',
        upload_to='branding/',
        blank=True,
        null=True,
    )
    whatsapp_url = models.URLField('WhatsApp', blank=True)
    vk_url = models.URLField('ВКонтакте', blank=True)
    info_card_1_label = models.CharField(
        'карточка 1 — текст',
        max_length=160,
        blank=True,
    )
    info_card_1_url = models.CharField(
        'карточка 1 — ссылка',
        max_length=500,
        blank=True,
    )
    info_card_2_label = models.CharField(
        'карточка 2 — текст',
        max_length=160,
        blank=True,
    )
    info_card_2_url = models.CharField(
        'карточка 2 — ссылка',
        max_length=500,
        blank=True,
    )
    cta_primary_label = models.CharField(
        'основная кнопка — текст',
        max_length=120,
        blank=True,
    )
    cta_primary_url = models.CharField(
        'основная кнопка — ссылка',
        max_length=500,
        blank=True,
    )
    cta_secondary_label = models.CharField(
        'вторая ссылка — текст',
        max_length=160,
        blank=True,
    )
    cta_secondary_url = models.CharField(
        'вторая ссылка — URL',
        max_length=500,
        blank=True,
    )
    privacy_policy_url = models.URLField(
        'политика конфиденциальности (URL)',
        blank=True,
        help_text='Ссылка в форме «Консультация» в боковой панели. Если пусто — в тексте используется заглушка.',
    )
    personal_data_notice_url = models.URLField(
        'обработка персональных данных (URL)',
        blank=True,
        help_text='Дополнительная ссылка в согласии боковой панели. Если пусто — заглушка.',
    )

    class Meta:
        verbose_name = 'настройки сайта (брендинг)'
        verbose_name_plural = 'настройки сайта (брендинг)'

    def save(self, *args, **kwargs):
        self.pk = 1
        super().save(*args, **kwargs)

    @classmethod
    def load(cls) -> 'SiteBranding':
        obj, _ = cls.objects.get_or_create(pk=1)
        return obj

    def __str__(self) -> str:
        return 'Настройки главной страницы'

    def display_site_name(self) -> str:
        return (self.site_name or '').strip() or 'Стоматология'


class NavMenuItem(models.Model):
    """Пункт меню в шапке сайта (дерево: верхний уровень и подпункты)."""

    class DropdownMode(models.TextChoices):
        NONE = 'none', 'нет (простая ссылка)'
        CHILDREN = 'children', 'Подпункты из админки'
        SERVICES = 'services', 'Список услуг (авто)'

    parent = models.ForeignKey(
        'self',
        on_delete=models.CASCADE,
        related_name='children',
        verbose_name='родитель',
        blank=True,
        null=True,
    )
    label = models.CharField('подпись', max_length=120)
    href = models.CharField(
        'ссылка',
        max_length=500,
        blank=True,
        help_text='Путь (/book/) или полный https://… Для режима «услуги» — страница списка услуг.',
    )
    dropdown_mode = models.CharField(
        'выпадающее меню',
        max_length=20,
        choices=DropdownMode.choices,
        default=DropdownMode.NONE,
    )
    sort_order = models.PositiveSmallIntegerField('порядок', default=0)
    is_active = models.BooleanField('показывать', default=True)

    class Meta:
        verbose_name = 'пункт меню шапки'
        verbose_name_plural = 'меню шапки'
        ordering = ['sort_order', 'pk']

    def __str__(self) -> str:
        if self.parent_id:
            return f'{self.parent.label} → {self.label}'
        return self.label

    def active_children(self):
        return self.children.filter(is_active=True).order_by('sort_order', 'pk')


class HeroSlide(models.Model):
    """Слайд баннера на главной."""

    title = models.CharField('заголовок', max_length=200)
    tab_label = models.CharField(
        'название на вкладке баннера',
        max_length=120,
        blank=True,
        help_text='Короткий текст кнопок переключения слайдов внизу. Если пусто — на вкладке дублируется заголовок.',
    )
    subtitle = models.TextField('подзаголовок', blank=True)
    image = models.ImageField(
        'изображение',
        upload_to='hero/',
        blank=True,
        null=True,
        help_text='По желанию: PNG с прозрачным фоном — рисунок ляжет поверх цветной панели баннера.',
    )
    image_fit = models.CharField(
        'вписывание изображения',
        max_length=10,
        choices=[
            ('contain', 'Вписать (целиком, возможны поля)'),
            ('cover', 'Заполнить область (обрезка)'),
        ],
        default='contain',
        help_text='Как картинка заполняет правую колонку баннера на сайте.',
    )
    image_pos_x = models.PositiveSmallIntegerField(
        'якорь по горизонтали, %',
        default=50,
        help_text='0 — лево, 50 — центр, 100 — право.',
    )
    image_pos_y = models.PositiveSmallIntegerField(
        'якорь по вертикали, %',
        default=100,
        help_text='0 — верх, 50 — центр, 100 — низ.',
    )
    image_zoom = models.PositiveSmallIntegerField(
        'масштаб, %',
        default=100,
        help_text='От 50 до 200. 100 — без увеличения.',
    )
    link_label = models.CharField('текст кнопки', max_length=80, blank=True)
    link_path = models.CharField(
        'путь ссылки',
        max_length=200,
        blank=True,
        help_text='Относительный путь, напр. /book/ или /services/. Не используется, если включена панель консультации.',
    )
    opens_consultation = models.BooleanField(
        'открывать панель консультации',
        default=False,
        help_text='Кнопка слайда открывает боковую форму вместо перехода по ссылке (нужен текст кнопки).',
    )
    sort_order = models.PositiveSmallIntegerField('порядок', default=0)
    is_active = models.BooleanField('показывать', default=True)

    class Meta:
        verbose_name = 'слайд баннера'
        verbose_name_plural = 'слайды баннера'
        ordering = ['sort_order', 'pk']

    def clean(self):
        errors = {}
        p = (self.link_path or '').strip()
        if p:
            if not p.startswith('/') or p.startswith('//'):
                errors['link_path'] = (
                    'Укажите относительный путь на сайте, начиная с одного / (например /book/).',
                )
        if self.image_pos_x > 100:
            errors['image_pos_x'] = 'Укажите значение от 0 до 100.'
        if self.image_pos_y > 100:
            errors['image_pos_y'] = 'Укажите значение от 0 до 100.'
        if self.image_zoom < 50 or self.image_zoom > 200:
            errors['image_zoom'] = 'Масштаб допустим от 50 до 200%.'
        if self.opens_consultation and not (self.link_label or '').strip():
            errors['link_label'] = (
                'Укажите текст кнопки, если включена панель консультации.',
            )
        if errors:
            raise ValidationError(errors)

    def tab_text(self) -> str:
        """Текст для вкладок карусели (отдельно от заголовка на слайде)."""
        t = (self.tab_label or '').strip()
        return t if t else self.title

    def __str__(self) -> str:
        return self.title
