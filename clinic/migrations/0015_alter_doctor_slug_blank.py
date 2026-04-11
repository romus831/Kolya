from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ('clinic', '0014_doctor_slug'),
    ]

    operations = [
        migrations.AlterField(
            model_name='doctor',
            name='slug',
            field=models.SlugField(
                'адрес на сайте',
                allow_unicode=True,
                blank=True,
                help_text='Часть URL карточки (/doctors/…/). Генерируется из фамилии и имени; при коллизии добавляется суффикс.',
                max_length=120,
                unique=True,
            ),
        ),
    ]
