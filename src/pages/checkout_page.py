"""Page Object for Checkout, Payment, and Order Confirmation pages."""

from __future__ import annotations

from pathlib import Path
import re

from playwright.sync_api import Locator

from pages.base_page import BasePage


class CheckoutPage(BasePage):
    """Encapsulates /checkout, /payment, and /payment_done interactions."""

    @property
    def delivery_address(self) -> Locator:
        """Locator for the rendered delivery address block on /checkout."""
        return self.locator("#address_delivery")

    @property
    def order_placed_heading(self) -> Locator:
        """Locator for the confirmation heading on /payment_done."""
        return self.locator('[data-qa="order-placed"]')

    def place_order(self, comment: str = "Automated E2E checkout test") -> None:
        """Add an optional order comment and proceed from /checkout to /payment."""
        self.locator('textarea[name="message"]').fill(comment)
        self.locator('a[href="/payment"]').click()
        self.page.wait_for_url("**/payment", wait_until="domcontentloaded")
        self._retry_if_overloaded()

    def submit_payment(
        self,
        *,
        name_on_card: str,
        card_number: str,
        cvc: str,
        expiry_month: str,
        expiry_year: str,
    ) -> None:
        """Fill test payment details and submit the order."""
        self.locator('[data-qa="name-on-card"]').fill(name_on_card)
        self.locator('[data-qa="card-number"]').fill(card_number)
        self.locator('[data-qa="cvc"]').fill(cvc)
        self.locator('[data-qa="expiry-month"]').fill(expiry_month)
        self.locator('[data-qa="expiry-year"]').fill(expiry_year)
        self.locator('[data-qa="pay-button"]').click()
        self.page.wait_for_url(re.compile(r".*/payment_done.*"), wait_until="domcontentloaded")

    def download_invoice(self, destination_dir: Path) -> Path:
        """Click Download Invoice, save the file to destination_dir, and return its path."""
        destination_dir.mkdir(parents=True, exist_ok=True)
        with self.page.expect_download() as download_info:
            self.locator('a[href*="/download_invoice"]').click()
        download = download_info.value
        target_path = destination_dir / download.suggested_filename
        download.save_as(str(target_path))
        return target_path
