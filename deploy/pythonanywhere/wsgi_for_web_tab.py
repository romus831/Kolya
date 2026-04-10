# Скопируйте всё ниже в WSGI configuration file на PythonAnywhere (вкладка Web).
# Замените USERNAME на ваш логин PythonAnywhere (как в romus831.pythonanywhere.com).

import os
import sys

PROJECT_HOME = '/home/USERNAME/Kolya'

if PROJECT_HOME not in sys.path:
    sys.path.insert(0, PROJECT_HOME)

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'config.settings')

from django.core.wsgi import get_wsgi_application

application = get_wsgi_application()
