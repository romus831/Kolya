# Generated manually for Doctor.photo

from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ('clinic', '0001_initial'),
    ]

    operations = [
        migrations.AddField(
            model_name='doctor',
            name='photo',
            field=models.ImageField(
                blank=True,
                null=True,
                upload_to='doctors/',
                verbose_name='фото',
            ),
        ),
    ]
