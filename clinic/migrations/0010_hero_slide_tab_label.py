from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ('clinic', '0009_site_header_nav'),
    ]

    operations = [
        migrations.AddField(
            model_name='heroslide',
            name='tab_label',
            field=models.CharField(
                blank=True,
                help_text='Короткий текст кнопок переключения слайдов внизу. Если пусто — на вкладке дублируется заголовок.',
                max_length=120,
                verbose_name='название на вкладке баннера',
            ),
        ),
    ]
