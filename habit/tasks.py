import logging

import requests
from celery import shared_task
from django.conf import settings
from django.utils import timezone

from .models import Reminder

logger = logging.getLogger(__name__)


def send_telegram_message(chat_id: str, message: str) -> bool:
    if not chat_id or not chat_id.strip():
        return False
    url = f"{settings.TELEGRAM_URL}{settings.TELEGRAM_TOKEN}/sendMessage"
    try:
        response = requests.get(
            url, params={"text": message, "chat_id": chat_id}, timeout=10
        )
        data = response.json()
        return response.ok and data.get("ok")
    except requests.RequestException:
        return False


@shared_task
def send_chat_id_reminder(reminder_id: int) -> None:
    reminder = Reminder.objects.select_related("useful_habit").get(id=reminder_id)

    chat_id = (reminder.telegram_chat_id or "").strip()
    if not chat_id:
        return

    habit = reminder.useful_habit
    text = f"Напоминание: привычка <{habit.action}> - {reminder.remind_at:%d.%m %H:%M}"

    sent = send_telegram_message(chat_id, text)
    if not sent:
        return  # Telegram недоступен - оставляем как есть, попробуем позже

    reminder.last_sent_at = timezone.now()
    if habit.periodicity == 1:  # одноразовая - снимаем со слота
        reminder.is_active = False
    else:  # повторяющаяся - следующий раз
        reminder.remind_at = reminder.next_remind_at()
    reminder.save(update_fields=["last_sent_at", "is_active", "remind_at"])


@shared_task
def send_due_reminders() -> int:
    """Periodic task: enqueue reminders that are due."""
    now = timezone.now()
    reminders = (
        Reminder.objects.select_related("useful_habit")
        .filter(is_active=True, remind_at__lte=now)
        .exclude(telegram_chat_id__isnull=True)
        .exclude(telegram_chat_id="")
    )
    count = 0
    for reminder in reminders:
        send_chat_id_reminder.delay(reminder.id)
        count += 1
    return count
