import logging

import requests
from django.conf import settings

logger = logging.getLogger(__name__)


def send_telegram_message(chat_id: str, message: str) -> bool:
    if not chat_id or not chat_id.strip():
        logger.warning("Пустой chat_id, сообщение не отправлено")
        return False

    url = f"{settings.TELEGRAM_URL}{settings.TELEGRAM_TOKEN}/sendMessage"
    try:
        response = requests.get(
            url, params={"text": message, "chat_id": chat_id}, timeout=10
        )
        data = response.json()
        return response.ok and data.get("ok")
    except requests.RequestException:
        logger.error("Telegram недоступен")
        return False
