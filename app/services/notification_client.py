"""Async client for order confirmation emails."""

import logging

import httpx

from app.config import get_settings

logger = logging.getLogger(__name__)


class NotificationConfigError(RuntimeError):
    """Raised when live delivery is requested without credentials."""


class NotificationClient:
    """Sends confirmations through the mail provider's HTTP API."""

    async def send_order_confirmation(self, email: str, order_id: str, total: float) -> None:
        settings = get_settings()
        if settings.notifications_mode != "live":
            logger.info("confirmation for %s (%s, %.2f) logged only", order_id, email, total)
            return
        if not settings.smtp_api_key:
            raise NotificationConfigError("SMTP_API_KEY is required for live notifications")
        async with httpx.AsyncClient(timeout=5.0) as client:
            response = await client.post(
                settings.notification_url,
                headers={"Authorization": f"Bearer {settings.smtp_api_key}"},
                json={
                    "to": email,
                    "subject": f"Order {order_id} confirmed",
                    "text": f"Thanks! Your total is ${total:.2f}.",
                },
            )
            response.raise_for_status()
        logger.info("confirmation sent for %s", order_id)
