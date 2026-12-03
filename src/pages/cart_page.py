"""Page Object for the Shopping Cart page (/view_cart)."""

from __future__ import annotations

from pages.base_page import BasePage


class CartPage(BasePage):
    """Encapsulates cart table inspection and item removal."""

    PATH = "/view_cart"

    def open_cart(self) -> None:
        """Open the shopping cart page."""
        self.open(self.PATH)

    def get_cart_item_names(self) -> list[str]:
        """Return product names currently in the cart table."""
        links = self.locator("#cart_info_table .cart_description h4 a")
        return [links.nth(i).inner_text().strip() for i in range(links.count())]

    def get_item_count(self) -> int:
        """Return the number of product rows in the cart table."""
        return self.locator("#cart_info_table tbody tr").count()

    def remove_first_item(self) -> None:
        """Remove the first item from the cart."""
        self.locator("#cart_info_table .cart_quantity_delete").first.click()

    def is_cart_empty_visible(self) -> bool:
        """Return True when the empty-cart banner is displayed."""
        return self.locator("#empty_cart").is_visible()
