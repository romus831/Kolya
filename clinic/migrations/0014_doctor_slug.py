from django.db import migrations, models
from django.utils.text import slugify


def populate_doctor_slugs(apps, schema_editor):
    Doctor = apps.get_model('clinic', 'Doctor')
    used: set[str] = set()
    for d in Doctor.objects.all().order_by('pk'):
        raw = f'{d.last_name}-{d.first_name}'.strip('-')
        base = slugify(raw, allow_unicode=True).strip('-') or f'doctor-{d.pk}'
        base = base[:100]
        candidate = base
        n = 0
        while candidate in used:
            n += 1
            suffix = f'-{n}'
            candidate = f'{base[: 120 - len(suffix)]}{suffix}'
        used.add(candidate)
        d.slug = candidate
        d.save(update_fields=['slug'])


class Migration(migrations.Migration):

    dependencies = [
        ('clinic', '0013_doctor_bio'),
    ]

    operations = [
        migrations.AddField(
            model_name='doctor',
            name='slug',
            field=models.SlugField(
                'адрес на сайте',
                allow_unicode=True,
                help_text='Часть URL карточки (/doctors/…/). Генерируется из фамилии и имени; при коллизии добавляется суффикс.',
                max_length=120,
                null=True,
                unique=False,
            ),
        ),
        migrations.RunPython(populate_doctor_slugs, migrations.RunPython.noop),
        migrations.AlterField(
            model_name='doctor',
            name='slug',
            field=models.SlugField(
                'адрес на сайте',
                allow_unicode=True,
                help_text='Часть URL карточки (/doctors/…/). Генерируется из фамилии и имени; при коллизии добавляется суффикс.',
                max_length=120,
                unique=True,
            ),
        ),
    ]
