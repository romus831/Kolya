from datetime import date, datetime, timedelta

from django import forms
from django.core.exceptions import ValidationError
from django.utils import timezone

from .booking_utils import doctor_allowed_for_service, doctors_for_service
from .models import Appointment, ContactMessage, Doctor, Service
from .slots import (
    BOOKING_HORIZON_DAYS,
    available_slots,
    is_slot_available,
    next_bookable_date,
)


class ConsultationQuickForm(forms.Form):
    """Боковая панель «Консультация»: только имя, телефон и согласие."""

    name = forms.CharField(
        label='Имя',
        max_length=200,
        widget=forms.TextInput(
            attrs={
                'class': 'consult-drawer__input',
                'autocomplete': 'name',
            },
        ),
    )
    phone = forms.CharField(
        label='Мобильный телефон',
        max_length=30,
        widget=forms.TextInput(
            attrs={
                'class': 'consult-drawer__input',
                'autocomplete': 'tel',
                'placeholder': '+7 000 000-00-00',
            },
        ),
    )
    consent = forms.BooleanField(
        label='Согласие на обработку данных',
        required=True,
        error_messages={'required': 'Нужно согласие на обработку персональных данных.'},
    )


class AppointmentForm(forms.ModelForm):
    """Полная форма записи (в т.ч. для сотрудников со сменой статуса)."""

    class Meta:
        model = Appointment
        fields = (
            'doctor',
            'service',
            'patient_name',
            'patient_phone',
            'starts_at',
            'status',
            'notes',
        )
        labels = {
            'starts_at': 'Дата и время, на которое записался клиент',
        }
        widgets = {
            'starts_at': forms.DateTimeInput(
                format='%Y-%m-%dT%H:%M',
                attrs={'type': 'datetime-local'},
            ),
            'notes': forms.Textarea(attrs={'rows': 3}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['starts_at'].input_formats = [
            '%Y-%m-%dT%H:%M',
            '%Y-%m-%d %H:%M:%S',
            '%d.%m.%Y %H:%M',
        ]


class ContactMessageForm(forms.ModelForm):
    class Meta:
        model = ContactMessage
        fields = ('name', 'phone', 'email', 'message')
        labels = {
            'name': 'Ваше имя',
            'phone': 'Телефон',
            'email': 'Email (необязательно)',
            'message': 'Сообщение',
        }
        widgets = {
            'message': forms.Textarea(attrs={'rows': 5, 'class': 'contact-message-input'}),
        }


class AppointmentBookingForm(forms.ModelForm):
    """Запись на приём с сайта: дата и слот из списка, без ручного ввода времени."""

    appointment_date = forms.DateField(
        label='Дата приёма',
        widget=forms.DateInput(
            attrs={'type': 'date', 'class': 'booking-date-input'},
        ),
    )
    slot_start = forms.CharField(
        label='Время',
        required=True,
        widget=forms.Select(
            attrs={
                'id': 'id_slot_start',
                'class': 'booking-slot-select',
                'title': 'Сначала выберите услугу, врача и дату — затем время из списка.',
            },
        ),
        error_messages={'required': 'Выберите время'},
    )

    class Meta:
        model = Appointment
        fields = (
            'doctor',
            'service',
            'patient_name',
            'patient_phone',
            'notes',
        )
        widgets = {
            'notes': forms.Textarea(attrs={'rows': 3}),
        }

    field_order = [
        'service',
        'doctor',
        'appointment_date',
        'slot_start',
        'patient_name',
        'patient_phone',
        'notes',
    ]

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        data = kwargs.get('data') or (args[0] if args else None)
        svc = None
        if data is not None:
            svc = self._posted_service(data)
        if svc is None:
            init = kwargs.get('initial') or {}
            raw = init.get('service')
            if raw not in (None, ''):
                try:
                    pk = int(raw)
                    svc = Service.objects.filter(pk=pk, is_active=True).first()
                except (TypeError, ValueError):
                    svc = None
        self.fields['doctor'].queryset = doctors_for_service(svc)
        self.fields['service'].queryset = Service.objects.filter(is_active=True)

        today = timezone.localdate()
        date_max = today + timedelta(days=BOOKING_HORIZON_DAYS)
        self.fields['appointment_date'].widget.attrs.setdefault(
            'min', today.isoformat()
        )
        self.fields['appointment_date'].widget.attrs.setdefault(
            'max', date_max.isoformat()
        )
        self.fields['appointment_date'].help_text = (
            f'Будние дни. Даты: {today:%d.%m.%Y} — {date_max:%d.%m.%Y}, время по Москве.'
        )
        if not self.is_bound:
            self.fields['appointment_date'].initial = next_bookable_date()

        choices: list[tuple[str, str]] = [
            ('', 'Сначала: услуга, врач и дата'),
        ]
        data = kwargs.get('data') or (args[0] if args else None)
        if data:
            doctor = self._posted_doctor(data)
            service = self._posted_service(data)
            day = self._posted_date(data)
            if doctor is not None and service is not None and day is not None:
                for dt, label in available_slots(doctor, service, day):
                    choices.append((dt.isoformat(), label))
        self.fields['slot_start'].widget.choices = choices

    def clean_appointment_date(self):
        d = self.cleaned_data['appointment_date']
        today = timezone.localdate()
        if d < today:
            raise ValidationError('Нельзя выбрать прошедшую дату.')
        if d > today + timedelta(days=BOOKING_HORIZON_DAYS):
            raise ValidationError('Дата слишком далеко в будущем.')
        if d.weekday() >= 5:
            raise ValidationError('В выходные запись недоступна.')
        return d

    @staticmethod
    def _posted_doctor(data) -> Doctor | None:
        raw = data.get('doctor')
        if raw in (None, ''):
            return None
        try:
            pk = int(raw)
        except (TypeError, ValueError):
            return None
        return Doctor.objects.filter(pk=pk, is_active=True).first()

    @staticmethod
    def _posted_service(data) -> Service | None:
        raw = data.get('service')
        if raw in (None, ''):
            return None
        try:
            pk = int(raw)
        except (TypeError, ValueError):
            return None
        return Service.objects.filter(pk=pk, is_active=True).first()

    @staticmethod
    def _posted_date(data) -> date | None:
        raw = data.get('appointment_date')
        if not raw:
            return None
        try:
            return datetime.strptime(str(raw), '%Y-%m-%d').date()
        except ValueError:
            return None

    def clean(self):
        cleaned = super().clean()
        doctor = cleaned.get('doctor')
        service = cleaned.get('service')
        day = cleaned.get('appointment_date')
        slot_val = (cleaned.get('slot_start') or '').strip()

        if doctor is not None and service is not None:
            if not doctor_allowed_for_service(doctor, service):
                self.add_error(
                    'doctor',
                    'Этот врач не ведёт приём по направлению этой услуги. Выберите другого врача.',
                )
                return cleaned

        if doctor is None or service is None or day is None:
            return cleaned

        allowed = {dt.isoformat() for dt, _ in available_slots(doctor, service, day)}
        if slot_val not in allowed:
            raise ValidationError(
                'Выбранное время недоступно. Обновите список слотов и выберите снова.',
            )

        try:
            starts_at = datetime.fromisoformat(slot_val.replace('Z', '+00:00'))
        except ValueError as e:
            raise ValidationError('Некорректное значение времени.') from e
        if timezone.is_naive(starts_at):
            starts_at = timezone.make_aware(
                starts_at, timezone.get_current_timezone()
            )

        slot_day = timezone.localtime(starts_at).date()
        if slot_day != day:
            raise ValidationError(
                'Дата начала приёма не совпадает с выбранным днём.',
            )

        if not is_slot_available(doctor, service, starts_at):
            raise ValidationError(
                'Это время только что заняли. Выберите другой слот.',
            )

        cleaned['resolved_starts_at'] = starts_at
        return cleaned

    def save(self, commit=True):
        instance = super().save(commit=False)
        instance.starts_at = self.cleaned_data['resolved_starts_at']
        instance.status = Appointment.Status.SCHEDULED
        if commit:
            instance.save()
        return instance
