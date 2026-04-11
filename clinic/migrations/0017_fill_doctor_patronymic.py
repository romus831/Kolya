from django.db import migrations

from clinic.patronymic_fill import suggest_patronymic


def forwards(apps, schema_editor):
    Doctor = apps.get_model('clinic', 'Doctor')
    for d in Doctor.objects.all().iterator():
        if (getattr(d, 'patronymic', '') or '').strip():
            continue
        p = suggest_patronymic(getattr(d, 'first_name', '') or '')
        if not p:
            continue
        d.patronymic = p
        d.save(update_fields=['patronymic'])


class Migration(migrations.Migration):

    dependencies = [
        ('clinic', '0016_doctor_patronymic'),
    ]

    operations = [
        migrations.RunPython(forwards, migrations.RunPython.noop),
    ]
