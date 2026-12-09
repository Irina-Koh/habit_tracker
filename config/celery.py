from __future__ import absolute_import, unicode_literals

import os

from celery import Celery
from celery.schedules import crontab

# Установка переменной окружения для настроек проекта
os.environ.setdefault("DJANGO_SETTINGS_MODULE", "config.settings")

# Создание экземпляра объекта Celery
app = Celery("config")

# Загрузка настроек из файла Django
app.config_from_object("django.conf:settings", namespace="CELERY")

app.conf.broker_transport_options = {"protocol": 2}


# Автоматическое обнаружение и регистрация задач из файлов tasks.py в приложениях Django
app.autodiscover_tasks()

CELERY_BEAT_SCHEDULE = {
    "send-due-reminders-every-minute": {
        "task": "myapp.tasks.send_due_reminders",
        "schedule": crontab(minute="*"),
    },
}
