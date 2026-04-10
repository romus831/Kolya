import django.db.models.deletion
from django.db import migrations, models


def seed_branches(apps, schema_editor):
    ServiceBranch = apps.get_model('clinic', 'ServiceBranch')
    if ServiceBranch.objects.exists():
        return
    rows = [
        ('implantation', 'Имплантация', 10),
        ('therapy', 'Терапия', 20),
        ('prosthetics', 'Протезирование', 30),
        ('orthodontics', 'Ортодонтия', 40),
        ('surgery', 'Хирургия', 50),
        ('aesthetic', 'Эстетическая стоматология', 60),
    ]
    for slug, name, order in rows:
        ServiceBranch.objects.create(
            slug=slug,
            name=name,
            sort_order=order,
            is_active=True,
        )


def unseed_branches(apps, schema_editor):
    ServiceBranch = apps.get_model('clinic', 'ServiceBranch')
    ServiceBranch.objects.all().delete()


class Migration(migrations.Migration):

    dependencies = [
        ('clinic', '0011_consultation_drawer'),
    ]

    operations = [
        migrations.CreateModel(
            name='ServiceBranch',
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
                ('name', models.CharField(max_length=120, verbose_name='название')),
                ('slug', models.SlugField(max_length=64, unique=True, verbose_name='код')),
                (
                    'sort_order',
                    models.PositiveSmallIntegerField(default=0, verbose_name='порядок'),
                ),
                ('is_active', models.BooleanField(default=True, verbose_name='активно')),
            ],
            options={
                'verbose_name': 'ветка / направление',
                'verbose_name_plural': 'ветки (направления)',
                'ordering': ['sort_order', 'name'],
            },
        ),
        migrations.AddField(
            model_name='service',
            name='branch',
            field=models.ForeignKey(
                blank=True,
                help_text='Если не указано — запись к любому врачу. Иначе — только к врачам этого направления (или без привязки к веткам).',
                null=True,
                on_delete=django.db.models.deletion.SET_NULL,
                related_name='services',
                to='clinic.servicebranch',
                verbose_name='направление',
            ),
        ),
        migrations.AddField(
            model_name='doctor',
            name='branches',
            field=models.ManyToManyField(
                blank=True,
                help_text='Пусто — врач доступен для любых услуг. Иначе — только для услуг с совпадающим направлением.',
                related_name='doctors',
                to='clinic.servicebranch',
                verbose_name='направления',
            ),
        ),
        migrations.RunPython(seed_branches, unseed_branches),
    ]
