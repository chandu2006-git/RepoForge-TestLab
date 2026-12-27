"""Settings loaded from environment variables."""

import os
from dataclasses import dataclass
from decimal import Decimal
from functools import lru_cache

from dotenv import load_dotenv


@dataclass
class Settings:
    """Runtime configuration for the service."""

    env: str
    log_level: str
    tax_rate: Decimal
    notifications_mode: str
    notification_url: str
    smtp_api_key: str | None


@lru_cache
def get_settings() -> Settings:
    """Read settings once, honouring a local .env file if present."""
    load_dotenv()
    return Settings(
        env=os.getenv("ORDERFLOW_ENV", "development"),
        log_level=os.getenv("ORDERFLOW_LOG_LEVEL", "INFO"),
        tax_rate=Decimal(os.getenv("ORDERFLOW_TAX_RATE", "0.0")),
        notifications_mode=os.getenv("ORDERFLOW_NOTIFICATIONS_MODE", "live"),
        notification_url=os.getenv(
            "ORDERFLOW_NOTIFICATION_URL", "https://api.mailer.example/v1/send"
        ),
        smtp_api_key=os.getenv("SMTP_API_KEY") or None,
    )
