from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ('clinic', '0006_site_branding_hero'),
    ]

    operations = [
        migrations.AddField(
            model_name='doctor',
            name='years_experience',
            field=models.PositiveSmallIntegerField(
                blank=True,
                help_text='Если указать — на карточке врача покажется блок «лет опыта».',
                null=True,
                verbose_name='стаж, лет',
            ),
        ),
    ]
