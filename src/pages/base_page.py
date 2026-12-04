"""Base Page Object with shared navigation and consent-handling utilities."""

from __future__ import annotations

from playwright.sync_api import Locator, Page

from utils.config import settings


class BasePage:
    """Base class inherited by all Page Objects."""

    def __init__(self, page: Page, base_url: str = settings.base_url) -> None:
        self.page = page
        self.base_url = base_url.rstrip("/")

    def open(self, path: str = "/") -> None:
        """Navigate to a relative path and dismiss cookie consent if present."""
        target = f"{self.base_url}/{path.lstrip('/')}" if path != "/" else self.base_url
        self.page.goto(target, wait_until="domcontentloaded")
        self._retry_if_overloaded()
        self._dismiss_consent_if_present()

    def _retry_if_overloaded(self, retries: int = 2) -> None:
        """Reload briefly if the public site returns a transient 'queue full' notice."""
        for attempt in range(retries):
            if "under heavy load" not in self.page.content().lower():
                return
            self.page.wait_for_timeout(1500 * (attempt + 1))
            self.page.reload(wait_until="domcontentloaded")

    def _dismiss_consent_if_present(self) -> None:
        """Dismiss Funding Choices GDPR consent modal when shown."""
        consent_button = self.page.locator("button.fc-cta-consent")
        if consent_button.count() > 0 and consent_button.first.is_visible():
            consent_button.first.click()

    def locator(self, selector: str) -> Locator:
        """Return a Playwright locator scoped to the current page."""
        return self.page.locator(selector)

    @property
    def logged_in_banner(self) -> Locator:
        """Locator for the 'Logged in as <name>' header link."""
        return self.page.locator("header a", has_text="Logged in as")

    @property
    def logout_link(self) -> Locator:
        """Locator for the authenticated Logout header link."""
        return self.page.locator('header a[href="/logout"]')
