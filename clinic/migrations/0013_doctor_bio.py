from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ('clinic', '0012_service_branch'),
    ]

    operations = [
        migrations.AddField(
            model_name='doctor',
            name='bio',
            field=models.TextField(
                blank=True,
                verbose_name='о враче',
                help_text='Текст для страницы врача: опыт, роль в клинике, подход к пациентам. Если пусто — на сайте покажется краткая подпись по специализации.',
            ),
        ),
    ]
