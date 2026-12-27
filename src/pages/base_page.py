"""Base Page Object with shared navigation utilities."""

from __future__ import annotations

from playwright.sync_api import Locator, Page, expect

from utils.config import settings


class BasePage:
    """Base class inherited by all Page Objects."""

    def __init__(self, page: Page, base_url: str = settings.base_url) -> None:
        self.page = page
        self.base_url = base_url.rstrip("/")

    def open(self, path: str = "/") -> None:
        """Navigate to a relative path (cookie consent is handled by a locator handler)."""
        target = f"{self.base_url}/{path.lstrip('/')}" if path != "/" else self.base_url
        self.page.goto(target, wait_until="domcontentloaded")
        self._retry_if_overloaded()

    @property
    def overload_notice(self) -> Locator:
        """Locator for the public site's transient 'under heavy load' notice."""
        return self.page.get_by_text("under heavy load")

    def _retry_if_overloaded(self, retries: int = 2) -> None:
        """Reload if the public site shows its transient 'under heavy load' notice.

        No fixed sleeps: after each reload, a web-first assertion polls until the
        notice is gone and returns as soon as it is, so a healthy page costs nothing.
        """
        if self.overload_notice.count() == 0:
            return
        for attempt in range(1, retries + 1):
            self.page.reload(wait_until="domcontentloaded")
            try:
                expect(self.overload_notice).to_have_count(0, timeout=5_000)
                return
            except AssertionError:
                if attempt == retries:
                    raise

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
