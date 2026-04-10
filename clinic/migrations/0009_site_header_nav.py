# Site header fields on SiteBranding + NavMenuItem with seed data

from django.db import migrations, models
import django.db.models.deletion


def seed_header_defaults(apps, schema_editor):
    SiteBranding = apps.get_model('clinic', 'SiteBranding')
    NavMenuItem = apps.get_model('clinic', 'NavMenuItem')
    sb = SiteBranding.objects.filter(pk=1).first()
    if sb:
        updates = {}
        if not (getattr(sb, 'cta_primary_label', None) or '').strip():
            updates['cta_primary_label'] = 'Запись на приём'
        if not (getattr(sb, 'cta_primary_url', None) or '').strip():
            updates['cta_primary_url'] = '/book/'
        if updates:
            SiteBranding.objects.filter(pk=1).update(**updates)
    if NavMenuItem.objects.exists():
        return
    NavMenuItem.objects.bulk_create(
        [
            NavMenuItem(
                parent_id=None,
                label='Услуги',
                href='/services/',
                dropdown_mode='services',
                sort_order=0,
                is_active=True,
            ),
            NavMenuItem(
                parent_id=None,
                label='Врачи',
                href='/doctors/',
                dropdown_mode='none',
                sort_order=10,
                is_active=True,
            ),
            NavMenuItem(
                parent_id=None,
                label='Запись',
                href='/book/',
                dropdown_mode='none',
                sort_order=20,
                is_active=True,
            ),
            NavMenuItem(
                parent_id=None,
                label='Контакты',
                href='/contact/',
                dropdown_mode='none',
                sort_order=30,
                is_active=True,
            ),
        ]
    )


def unseed_nav(apps, schema_editor):
    NavMenuItem = apps.get_model('clinic', 'NavMenuItem')
    NavMenuItem.objects.all().delete()


class Migration(migrations.Migration):

    dependencies = [
        ('clinic', '0008_hero_slide_image_layout'),
    ]

    operations = [
        migrations.AddField(
            model_name='sitebranding',
            name='address_line',
            field=models.CharField(blank=True, max_length=240, verbose_name='адрес'),
        ),
        migrations.AddField(
            model_name='sitebranding',
            name='callback_label',
            field=models.CharField(
                blank=True, max_length=80, verbose_name='текст «заказать звонок»'
            ),
        ),
        migrations.AddField(
            model_name='sitebranding',
            name='callback_url',
            field=models.CharField(
                blank=True,
                help_text='Путь на сайте или полный URL',
                max_length=500,
                verbose_name='ссылка «заказать звонок»',
            ),
        ),
        migrations.AddField(
            model_name='sitebranding',
            name='city',
            field=models.CharField(
                blank=True, max_length=120, verbose_name='город (верхняя строка)'
            ),
        ),
        migrations.AddField(
            model_name='sitebranding',
            name='cta_primary_label',
            field=models.CharField(
                blank=True, max_length=120, verbose_name='основная кнопка — текст'
            ),
        ),
        migrations.AddField(
            model_name='sitebranding',
            name='cta_primary_url',
            field=models.CharField(
                blank=True, max_length=500, verbose_name='основная кнопка — ссылка'
            ),
        ),
        migrations.AddField(
            model_name='sitebranding',
            name='cta_secondary_label',
            field=models.CharField(
                blank=True, max_length=160, verbose_name='вторая ссылка — текст'
            ),
        ),
        migrations.AddField(
            model_name='sitebranding',
            name='cta_secondary_url',
            field=models.CharField(
                blank=True, max_length=500, verbose_name='вторая ссылка — URL'
            ),
        ),
        migrations.AddField(
            model_name='sitebranding',
            name='email',
            field=models.CharField(blank=True, max_length=120, verbose_name='email (текст)'),
        ),
        migrations.AddField(
            model_name='sitebranding',
            name='hours_line',
            field=models.CharField(
                blank=True, max_length=120, verbose_name='режим работы'
            ),
        ),
        migrations.AddField(
            model_name='sitebranding',
            name='info_card_1_label',
            field=models.CharField(
                blank=True, max_length=160, verbose_name='карточка 1 — текст'
            ),
        ),
        migrations.AddField(
            model_name='sitebranding',
            name='info_card_1_url',
            field=models.CharField(
                blank=True, max_length=500, verbose_name='карточка 1 — ссылка'
            ),
        ),
        migrations.AddField(
            model_name='sitebranding',
            name='info_card_2_label',
            field=models.CharField(
                blank=True, max_length=160, verbose_name='карточка 2 — текст'
            ),
        ),
        migrations.AddField(
            model_name='sitebranding',
            name='info_card_2_url',
            field=models.CharField(
                blank=True, max_length=500, verbose_name='карточка 2 — ссылка'
            ),
        ),
        migrations.AddField(
            model_name='sitebranding',
            name='logo',
            field=models.ImageField(
                blank=True,
                null=True,
                upload_to='branding/',
                verbose_name='логотип',
            ),
        ),
        migrations.AddField(
            model_name='sitebranding',
            name='phone_display',
            field=models.CharField(
                blank=True,
                help_text='Например: +7 423 2-790-522',
                max_length=80,
                verbose_name='телефон (как показать)',
            ),
        ),
        migrations.AddField(
            model_name='sitebranding',
            name='phone_e164',
            field=models.CharField(
                blank=True,
                help_text='Цифры и +, например +74232790522 — для ссылки tel:',
                max_length=40,
                verbose_name='телефон для звонка (tel:)',
            ),
        ),
        migrations.AddField(
            model_name='sitebranding',
            name='site_name',
            field=models.CharField(
                blank=True,
                help_text='Если пусто — «Стоматология».',
                max_length=120,
                verbose_name='название в шапке',
            ),
        ),
        migrations.AddField(
            model_name='sitebranding',
            name='vk_url',
            field=models.URLField(blank=True, verbose_name='ВКонтакте'),
        ),
        migrations.AddField(
            model_name='sitebranding',
            name='whatsapp_url',
            field=models.URLField(blank=True, verbose_name='WhatsApp'),
        ),
        migrations.CreateModel(
            name='NavMenuItem',
            fields=[
                (
                    'id',
                    models.BigAutoField(
                        auto_created=True,
                        primary_key=True,
                        serialize=False,
                        verbose_name='ID',
                    ),
                ),
                ('label', models.CharField(max_length=120, verbose_name='подпись')),
                (
                    'href',
                    models.CharField(
                        blank=True,
                        help_text='Путь (/book/) или полный https://… Для режима «услуги» — страница списка услуг.',
                        max_length=500,
                        verbose_name='ссылка',
                    ),
                ),
                (
                    'dropdown_mode',
                    models.CharField(
                        choices=[
                            ('none', 'нет (простая ссылка)'),
                            ('children', 'Подпункты из админки'),
                            ('services', 'Список услуг (авто)'),
                        ],
                        default='none',
                        max_length=20,
                        verbose_name='выпадающее меню',
                    ),
                ),
                (
                    'sort_order',
                    models.PositiveSmallIntegerField(default=0, verbose_name='порядок'),
                ),
                ('is_active', models.BooleanField(default=True, verbose_name='показывать')),
                (
                    'parent',
                    models.ForeignKey(
                        blank=True,
                        null=True,
                        on_delete=django.db.models.deletion.CASCADE,
                        related_name='children',
                        to='clinic.navmenuitem',
                        verbose_name='родитель',
                    ),
                ),
            ],
            options={
                'verbose_name': 'пункт меню шапки',
                'verbose_name_plural': 'меню шапки',
                'ordering': ['sort_order', 'pk'],
            },
        ),
        migrations.RunPython(seed_header_defaults, unseed_nav),
    ]
