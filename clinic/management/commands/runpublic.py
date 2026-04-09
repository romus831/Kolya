from django.core.management import call_command
from django.core.management.base import BaseCommand


class Command(BaseCommand):
    help = (
        'Dev-сервер на 0.0.0.0:8000. '
        'Опция --noreload отключает автоперезапуск при правках кода (удобно для стабильных сессий). '
        'Для доступа по LAN: DJANGO_ALLOWED_HOSTS=IPv4 из ipconfig. См. config/settings.py.'
    )

    def add_arguments(self, parser):
        parser.add_argument(
            'addrport',
            nargs='?',
            default='0.0.0.0:8000',
            help='Адрес и порт (по умолчанию 0.0.0.0:8000).',
        )
        parser.add_argument(
            '--noreload',
            action='store_true',
            help='Не перезапускать сервер при изменении кода.',
        )

    def handle(self, *args, **options):
        call_command(
            'runserver',
            options['addrport'],
            use_reloader=not options['noreload'],
        )
