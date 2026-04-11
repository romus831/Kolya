from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ('clinic', '0015_alter_doctor_slug_blank'),
    ]

    operations = [
        migrations.AddField(
            model_name='doctor',
            name='patronymic',
            field=models.CharField(blank=True, max_length=100, verbose_name='отчество'),
        ),
        migrations.AlterModelOptions(
            name='doctor',
            options={
                'ordering': ['last_name', 'first_name', 'patronymic'],
                'verbose_name': 'врач',
                'verbose_name_plural': 'врачи',
            },
        ),
    ]
