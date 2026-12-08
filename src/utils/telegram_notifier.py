"""Telegram Bot notification helper for token expiry warnings and error alerts."""

import logging
import httpx
from src.config import get_settings

logger = logging.getLogger(__name__)


class TelegramNotifier:
    """Sends messages to a configured Telegram chat via Bot API."""

    def __init__(self, bot_token: str | None = None, chat_id: str | None = None) -> None:
        settings = get_settings()
        self.bot_token = bot_token if bot_token is not None else settings.telegram_bot_token
        self.chat_id = chat_id if chat_id is not None else settings.telegram_chat_id

    def send_message(self, text: str) -> bool:
        """Send a plain/HTML message to Telegram. Returns True if sent, False if unconfigured."""
        if not self.bot_token or not self.chat_id:
            logger.warning("Telegram credentials not configured; skipping notification.")
            return False

        url = f"https://api.telegram.org/bot{self.bot_token}/sendMessage"
        payload = {
            "chat_id": self.chat_id,
            "text": text,
            "disable_web_page_preview": True,
        }

        with httpx.Client(timeout=15.0) as client:
            response = client.post(url, json=payload)
            response.raise_for_status()

        logger.info("Sent Telegram notification.")
        return True

    def send_token_expiry_alert(self, days_left: int, mobile_login_url: str) -> bool:
        """Warn user that LinkedIn OAuth token is expiring and share mobile login link."""
        message = (
            f"LinkedAI Daily Alert: Your LinkedIn access token expires in {days_left} day(s).\n\n"
            f"Tap this link on your phone to renew for another 60 days:\n{mobile_login_url}"
        )
        return self.send_message(message)