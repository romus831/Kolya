from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ('clinic', '0010_hero_slide_tab_label'),
    ]

    operations = [
        migrations.AddField(
            model_name='heroslide',
            name='opens_consultation',
            field=models.BooleanField(
                default=False,
                help_text='Кнопка слайда открывает боковую форму вместо перехода по ссылке (нужен текст кнопки).',
                verbose_name='открывать панель консультации',
            ),
        ),
        migrations.AlterField(
            model_name='heroslide',
            name='link_path',
            field=models.CharField(
                blank=True,
                help_text='Относительный путь, напр. /book/ или /services/. Не используется, если включена панель консультации.',
                max_length=200,
                verbose_name='путь ссылки',
            ),
        ),
        migrations.AddField(
            model_name='sitebranding',
            name='personal_data_notice_url',
            field=models.URLField(
                blank=True,
                help_text='Дополнительная ссылка в согласии боковой панели. Если пусто — заглушка.',
                verbose_name='обработка персональных данных (URL)',
            ),
        ),
        migrations.AddField(
            model_name='sitebranding',
            name='privacy_policy_url',
            field=models.URLField(
                blank=True,
                help_text='Ссылка в форме «Консультация» в боковой панели. Если пусто — в тексте используется заглушка.',
                verbose_name='политика конфиденциальности (URL)',
            ),
        ),
    ]
