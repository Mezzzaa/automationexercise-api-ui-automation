"""Page Object for the Contact Us page (/contact_us)."""

from __future__ import annotations

from pages.base_page import BasePage


class ContactPage(BasePage):
    """Encapsulates Contact Us form submission and confirmation banner."""

    PATH = "/contact_us"

    def open_contact(self) -> None:
        """Open the Contact Us page."""
        self.open(self.PATH)

    def submit_inquiry(self, name: str, email: str, subject: str, message: str) -> str:
        """Fill and submit the contact form, accepting the confirmation alert."""
        self.locator('[data-qa="name"]').fill(name)
        self.locator('[data-qa="email"]').fill(email)
        self.locator('[data-qa="subject"]').fill(subject)
        self.locator('[data-qa="message"]').fill(message)

        self.page.once("dialog", lambda dialog: dialog.accept())
        self.locator('[data-qa="submit-button"]').click()

        banner = self.locator(".contact-form .status.alert-success")
        banner.wait_for(state="visible")
        return banner.inner_text().strip()
