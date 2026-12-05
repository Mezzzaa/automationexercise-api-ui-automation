"""Centralized environment-backed configuration for API and UI tests."""

from __future__ import annotations

from dataclasses import dataclass
import os

from dotenv import load_dotenv

load_dotenv()


def _parse_bool(value: str | None, default: bool = True) -> bool:
    if value is None:
        return default
    return value.strip().lower() in {"1", "true", "yes", "on"}


@dataclass(frozen=True)
class Settings:
    """Immutable runtime settings loaded from environment variables."""

    base_url: str = os.getenv("BASE_URL", "https://automationexercise.com").rstrip("/")
    api_timeout: int = int(os.getenv("API_TIMEOUT", "25"))
    headless: bool = _parse_bool(os.getenv("HEADLESS"), default=True)
    slow_mo: int = int(os.getenv("SLOW_MO", "0"))
    ui_timeout_ms: int = int(os.getenv("UI_TIMEOUT_MS", "30000"))


settings = Settings()
