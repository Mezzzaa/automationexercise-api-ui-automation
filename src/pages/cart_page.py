"""Page Object for the Shopping Cart page (/view_cart)."""

from __future__ import annotations

from playwright.sync_api import Locator

from pages.base_page import BasePage


class CartPage(BasePage):
    """Encapsulates cart table inspection and item removal."""

    PATH = "/view_cart"

    @property
    def cart_rows(self) -> Locator:
        """Locator for product rows in the cart table."""
        return self.locator("#cart_info_table tbody tr")

    @property
    def cart_item_links(self) -> Locator:
        """Locator for product title links inside the cart table."""
        return self.locator("#cart_info_table .cart_description h4 a")

    @property
    def empty_cart_banner(self) -> Locator:
        """Locator for the empty-cart confirmation banner."""
        return self.locator("#empty_cart")

    def open_cart(self) -> None:
        """Open the shopping cart page."""
        self.open(self.PATH)

    def remove_first_item(self) -> None:
        """Remove the first item from the cart."""
        self.locator("#cart_info_table .cart_quantity_delete").first.click()

    def proceed_to_checkout(self) -> None:
        """Click 'Proceed To Checkout' and wait for /checkout navigation."""
        self.locator("a.check_out").click()
        self.page.wait_for_url("**/checkout", wait_until="domcontentloaded")
        self._retry_if_overloaded()
