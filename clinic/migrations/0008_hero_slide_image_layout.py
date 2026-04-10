# Generated manually for hero slide image layout fields

from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ('clinic', '0007_doctor_years_experience'),
    ]

    operations = [
        migrations.AddField(
            model_name='heroslide',
            name='image_fit',
            field=models.CharField(
                choices=[
                    ('contain', 'Вписать (целиком, возможны поля)'),
                    ('cover', 'Заполнить область (обрезка)'),
                ],
                default='contain',
                help_text='Как картинка заполняет правую колонку баннера на сайте.',
                max_length=10,
                verbose_name='вписывание изображения',
            ),
        ),
        migrations.AddField(
            model_name='heroslide',
            name='image_pos_x',
            field=models.PositiveSmallIntegerField(
                default=50,
                help_text='0 — лево, 50 — центр, 100 — право.',
                verbose_name='якорь по горизонтали, %',
            ),
        ),
        migrations.AddField(
            model_name='heroslide',
            name='image_pos_y',
            field=models.PositiveSmallIntegerField(
                default=100,
                help_text='0 — верх, 50 — центр, 100 — низ.',
                verbose_name='якорь по вертикали, %',
            ),
        ),
        migrations.AddField(
            model_name='heroslide',
            name='image_zoom',
            field=models.PositiveSmallIntegerField(
                default=100,
                help_text='От 50 до 200. 100 — без увеличения.',
                verbose_name='масштаб, %',
            ),
        ),
    ]
