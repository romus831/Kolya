from django.contrib import admin
from django.contrib.admin.widgets import RelatedFieldWidgetWrapper
from django.utils import timezone
from django.utils.html import format_html

from .forms import AppointmentForm
from .models import Appointment, Doctor, Service


_CHANGE_LIST_COMPACT = 'admin/clinic/change_list_compact_add.html'


@admin.register(Service)
class ServiceAdmin(admin.ModelAdmin):
    change_list_template = _CHANGE_LIST_COMPACT
    list_display = ('name', 'price', 'duration_minutes', 'is_active')
    list_filter = ('is_active',)
    search_fields = ('name', 'description')


@admin.register(Doctor)
class DoctorAdmin(admin.ModelAdmin):
    change_list_template = _CHANGE_LIST_COMPACT
    change_form_template = 'admin/clinic/doctor/change_form.html'
    list_display = (
        'last_name',
        'first_name',
        'photo_thumb',
        'specialization',
        'phone',
        'is_active',
    )
    list_filter = ('is_active',)
    search_fields = ('last_name', 'first_name', 'specialization', 'phone')
    fields = (
        'last_name',
        'first_name',
        'specialization',
        'license_number',
        'phone',
        'photo',
        'is_active',
    )

    @admin.display(description='фото')
    def photo_thumb(self, obj):
        if obj.photo:
            return format_html(
                '<img src="{}" alt="" style="height:40px;width:40px;object-fit:cover;border-radius:4px;" />',
                obj.photo.url,
            )
        return '—'


@admin.register(Appointment)
class AppointmentAdmin(admin.ModelAdmin):
    change_list_template = _CHANGE_LIST_COMPACT
    form = AppointmentForm
    list_display = (
        'starts_at_display',
        'patient_name',
        'patient_phone',
        'doctor',
        'service',
        'status',
        'created_at',
    )
    list_filter = ('status', 'doctor', 'starts_at')
    search_fields = ('patient_name', 'patient_phone', 'notes')
    date_hierarchy = 'starts_at'
    autocomplete_fields = ('doctor', 'service')
    readonly_fields = ('created_at',)
    fieldsets = (
        (
            'Пациент',
            {
                'fields': ('patient_name', 'patient_phone'),
            },
        ),
        (
            'Приём',
            {
                'fields': ('doctor', 'service', 'starts_at'),
            },
        ),
        (
            'Статус и комментарий',
            {
                'fields': ('status', 'notes'),
            },
        ),
        (
            'Системная информация',
            {
                'fields': ('created_at',),
                'classes': ('collapse',),
            },
        ),
    )

    @admin.display(description='дата и время приёма', ordering='starts_at')
    def starts_at_display(self, obj):
        if obj.starts_at is None:
            return '—'
        return timezone.localtime(obj.starts_at).strftime('%d.%m.%Y %H:%M')

    def formfield_for_foreignkey(self, db_field, request, **kwargs):
        formfield = super().formfield_for_foreignkey(db_field, request, **kwargs)
        if db_field.name in ('doctor', 'service'):
            w = formfield.widget
            if isinstance(w, RelatedFieldWidgetWrapper):
                w.can_add_related = False
        return formfield
