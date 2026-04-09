from django.db import models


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

    class Meta:
        verbose_name = 'услуга'
        verbose_name_plural = 'услуги'
        ordering = ['name']

    def __str__(self) -> str:
        return self.name


class Doctor(models.Model):
    """Врач клиники."""

    first_name = models.CharField('имя', max_length=100)
    last_name = models.CharField('фамилия', max_length=100)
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
    is_active = models.BooleanField('принимает пациентов', default=True)

    class Meta:
        verbose_name = 'врач'
        verbose_name_plural = 'врачи'
        ordering = ['last_name', 'first_name']

    def __str__(self) -> str:
        return f'{self.last_name} {self.first_name}'.strip()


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
