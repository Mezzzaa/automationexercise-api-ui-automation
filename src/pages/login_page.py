"""Page Object for the AutomationExercise Login / Signup page (/login)."""

from __future__ import annotations

from playwright.sync_api import Locator

from pages.base_page import BasePage


class LoginPage(BasePage):
    """Encapsulates login, logout, and authentication feedback locators."""

    PATH = "/login"

    @property
    def login_error(self) -> Locator:
        """Locator for the inline invalid-credentials validation message."""
        return self.locator(".login-form p")

    def open_login(self) -> None:
        """Open the login/signup page."""
        self.open(self.PATH)

    def login(self, email: str, password: str) -> None:
        """Fill credentials, submit the login form, and wait for redirect or error."""
        self.locator('[data-qa="login-email"]').fill(email)
        self.locator('[data-qa="login-password"]').fill(password)
        self.locator('[data-qa="login-button"]').click()
        login_result = self.logout_link.or_(self.login_error)
        login_result.or_(self.overload_notice).wait_for(state="visible")
        self._retry_if_overloaded()
        login_result.wait_for(state="visible")

    def logout(self) -> None:
        """Click the Logout header link and wait for redirect to /login."""
        self.logout_link.click()
        self.page.wait_for_url("**/login", wait_until="domcontentloaded")
