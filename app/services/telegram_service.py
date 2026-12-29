import logging

import requests
from flask import current_app


logger = logging.getLogger(__name__)


def send_telegram_message(text):
    """Надсилає повідомлення в Telegram-канал."""

    token = current_app.config["TELEGRAM_BOT_TOKEN"]
    channel_id = current_app.config["TELEGRAM_CHANNEL_ID"]

    url = f"https://api.telegram.org/bot{token}/sendMessage"

    payload = {
        "chat_id": channel_id,
        "text": text,
        "parse_mode": "HTML",
    }

    try:
        response = requests.post(
            url,
            json=payload,
            timeout=10,
        )
        response.raise_for_status()

        result = response.json()

        if not result.get("ok"):
            logger.error(
                "Telegram API error: %s",
                result.get("description", "Unknown error"),
            )
            return None

        logger.info("Telegram message sent successfully")

        return result["result"]

    except requests.RequestException:
        logger.exception("Failed to send Telegram message")
        return None
