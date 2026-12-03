"""Page Object for the AutomationExercise Login / Signup page (/login)."""

from __future__ import annotations

from pages.base_page import BasePage


class LoginPage(BasePage):
    """Encapsulates login, logout, and authentication feedback selectors."""

    PATH = "/login"

    def open_login(self) -> None:
        """Open the login/signup page."""
        self.open(self.PATH)

    def login(self, email: str, password: str) -> None:
        """Fill credentials and submit the login form."""
        self.locator('[data-qa="login-email"]').fill(email)
        self.locator('[data-qa="login-password"]').fill(password)
        with self.page.expect_navigation(wait_until="domcontentloaded"):
            self.locator('[data-qa="login-button"]').click()

    def get_login_error_message(self) -> str:
        """Return inline validation error shown for invalid credentials."""
        return self.locator(".login-form p").inner_text().strip()

    def is_logged_in(self) -> bool:
        """Return True if the authenticated header link is visible."""
        return self.locator('header a[href="/logout"]').is_visible()

    def logout(self) -> None:
        """Click the Logout header link."""
        with self.page.expect_navigation(wait_until="domcontentloaded"):
            self.locator('header a[href="/logout"]').click()
