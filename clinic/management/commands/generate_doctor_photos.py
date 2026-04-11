from django.core.files.base import ContentFile
from django.core.management.base import BaseCommand, CommandError
from django.db.models import Q

from clinic.models import Doctor
from clinic.real_portrait_fetch import fetch_portraits_or_raise


class Command(BaseCommand):
    help = (
        'Загрузить фото врачей с randomuser.me (JPEG 400x500). '
        'Нужен интернет. Только для демо — см. https://randomuser.me/copyright. '
        'По умолчанию только у кого нет фото; --replace — у всех.'
    )

    def add_arguments(self, parser):
        parser.add_argument(
            '--replace',
            action='store_true',
            help='Перезаписать и у тех, у кого уже есть фото.',
        )

    def handle(self, *args, **options):
        replace: bool = options['replace']

        qs = Doctor.objects.all().order_by('pk')
        if not replace:
            qs = qs.filter(Q(photo='') | Q(photo__isnull=True))

        doctors = list(qs)
        if not doctors:
            self.stdout.write('Нет врачей для обработки.')
            return

        try:
            blobs = fetch_portraits_or_raise(len(doctors))
        except RuntimeError as e:
            raise CommandError(
                f'Не удалось загрузить портреты (randomuser.me): {e}. '
                'Проверьте интернет и повторите.',
            ) from e

        n = 0
        for d, data in zip(doctors, blobs, strict=True):
            if d.photo:
                d.photo.delete(save=False)
            name = f'portrait_{d.pk}.jpg'
            d.photo.save(name, ContentFile(data), save=True)
            n += 1
            self.stdout.write(f'{d.pk}: {d.get_full_name()} -> {d.photo.name}')

        self.stdout.write(self.style.SUCCESS(f'Готово: обновлено врачей: {n}.'))
        self.stdout.write('Фото: randomuser.me — для демо; см. https://randomuser.me/copyright')
