from django.contrib import admin
from django.contrib.admin.views.main import ChangeList
from django.contrib.admin.widgets import RelatedFieldWidgetWrapper
from django.contrib.auth.admin import GroupAdmin as AuthGroupAdmin
from django.contrib.auth.admin import UserAdmin as AuthUserAdmin
from django.contrib.auth.models import Group, User
from django.utils import timezone
from django.utils.html import format_html
from django.utils.text import capfirst

from .forms import AppointmentForm
from .models import (
    Appointment,
    ContactMessage,
    Doctor,
    HeroSlide,
    NavMenuItem,
    Service,
    ServiceBranch,
    SiteBranding,
)


_CHANGE_LIST_COMPACT = 'admin/clinic/change_list_compact_add.html'


class RussianTitleChangeList(ChangeList):
    """Заголовок списка: мн.ч. («Врачи»), без фразы «Выберите врач для изменения»."""

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        custom = getattr(self.model_admin, 'changelist_page_title', None)
        self.title = (
            custom if custom is not None else capfirst(self.opts.verbose_name_plural)
        )


class ClinicChangelistMixin:
    change_list_template = _CHANGE_LIST_COMPACT

    def get_changelist(self, request, **kwargs):
        return RussianTitleChangeList


class ClinicModelAdmin(ClinicChangelistMixin, admin.ModelAdmin):
    pass


@admin.register(ServiceBranch)
class ServiceBranchAdmin(ClinicModelAdmin):
    list_display = ('name', 'slug', 'sort_order', 'is_active')
    list_editable = ('sort_order', 'is_active')
    search_fields = ('name', 'slug')
    ordering = ('sort_order', 'name')


@admin.register(Service)
class ServiceAdmin(ClinicModelAdmin):
    list_display = ('name', 'branch', 'price', 'duration_minutes', 'is_active')
    list_filter = ('is_active', 'branch')
    search_fields = ('name', 'description')


@admin.register(Doctor)
class DoctorAdmin(ClinicModelAdmin):
    change_form_template = 'admin/clinic/doctor/change_form.html'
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
    search_fields = (
        'last_name',
        'first_name',
        'patronymic',
        'slug',
        'specialization',
        'phone',
    )
    filter_horizontal = ('branches',)
    fields = (
        'last_name',
        'first_name',
        'patronymic',
        'slug',
        'specialization',
        'bio',
        'branches',
        'years_experience',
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
class AppointmentAdmin(ClinicModelAdmin):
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


@admin.register(SiteBranding)
class SiteBrandingAdmin(ClinicModelAdmin):
    fieldsets = (
        (
            'Главная страница',
            {
                'fields': ('years_experience', 'patients_hint'),
            },
        ),
        (
            'Контакты (шапка и страница «Контакты»)',
            {
                'fields': (
                    'city',
                    'address_line',
                    'phone_display',
                    'phone_e164',
                    'callback_label',
                    'callback_url',
                    'hours_line',
                    'email',
                ),
                'description': 'Телефон, город и адрес выводятся на странице «Контакты». Поле «режим работы» — текст под ними (если пусто — показывается короткая подсказка).',
            },
        ),
        (
            'Бренд и слоган',
            {
                'fields': ('site_name', 'tagline', 'logo'),
            },
        ),
        (
            'Соцсети',
            {
                'fields': ('whatsapp_url', 'vk_url'),
            },
        ),
        (
            'Информационные блоки (карточки в шапке)',
            {
                'fields': (
                    'info_card_1_label',
                    'info_card_1_url',
                    'info_card_2_label',
                    'info_card_2_url',
                ),
            },
        ),
        (
            'Кнопки записи',
            {
                'fields': (
                    'cta_primary_label',
                    'cta_primary_url',
                    'cta_secondary_label',
                    'cta_secondary_url',
                ),
            },
        ),
        (
            'Политики (боковая форма «Консультация»)',
            {
                'fields': ('personal_data_notice_url', 'privacy_policy_url'),
            },
        ),
    )

    def has_add_permission(self, request):
        return not SiteBranding.objects.exists()

    def has_delete_permission(self, request, obj=None):
        return False


@admin.register(NavMenuItem)
class NavMenuItemAdmin(ClinicModelAdmin):
    changelist_page_title = 'Меню шапки'
    list_display = (
        'label',
        'parent',
        'dropdown_mode',
        'href_short',
        'sort_order',
        'is_active',
    )
    list_editable = ('sort_order', 'is_active')
    list_filter = ('is_active', 'dropdown_mode', 'parent')
    search_fields = ('label', 'href')
    ordering = ('sort_order', 'pk')
    autocomplete_fields = ('parent',)

    @admin.display(description='ссылка')
    def href_short(self, obj):
        h = (obj.href or '').strip()
        if len(h) > 48:
            return h[:45] + '…'
        return h or '—'


@admin.register(HeroSlide)
class HeroSlideAdmin(ClinicModelAdmin):
    change_form_template = 'admin/clinic/heroslide/change_form.html'
    list_display = (
        'title',
        'tab_label',
        'opens_consultation',
        'sort_order',
        'is_active',
        'link_path',
    )
    list_filter = ('is_active',)
    list_editable = ('sort_order', 'is_active')
    fieldsets = (
        (
            None,
            {
                'fields': (
                    'title',
                    'tab_label',
                    'subtitle',
                    'is_active',
                    'sort_order',
                ),
            },
        ),
        (
            'Изображение баннера',
            {
                'fields': (
                    'image',
                    'image_fit',
                    'image_pos_x',
                    'image_pos_y',
                    'image_zoom',
                ),
            },
        ),
        (
            'Кнопка и ссылка',
            {
                'fields': ('link_label', 'link_path', 'opens_consultation'),
            },
        ),
    )


@admin.register(ContactMessage)
class ContactMessageAdmin(ClinicModelAdmin):
    list_display = ('name', 'phone', 'email', 'created_at', 'is_handled')
    list_filter = ('is_handled', 'created_at')
    search_fields = ('name', 'phone', 'email', 'message')
    readonly_fields = ('created_at',)
    ordering = ('-created_at',)


admin.site.unregister(Group)
admin.site.unregister(User)


@admin.register(Group)
class GroupAdmin(ClinicChangelistMixin, AuthGroupAdmin):
    pass


@admin.register(User)
class UserAdmin(ClinicChangelistMixin, AuthUserAdmin):
    pass
