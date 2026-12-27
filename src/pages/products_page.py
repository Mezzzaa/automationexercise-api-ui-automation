"""Page Object for the Products catalog and search page (/products)."""

from __future__ import annotations

import re

from playwright.sync_api import Locator

from pages.base_page import BasePage


class ProductsPage(BasePage):
    """Encapsulates product listing, search, and add-to-cart interactions."""

    PATH = "/products"

    @property
    def product_titles(self) -> Locator:
        """Locator for all rendered product title elements in the grid."""
        return self.locator(".features_items .productinfo p")

    def open_products(self) -> None:
        """Open the All Products page."""
        self.open(self.PATH)

    def search(self, query: str) -> None:
        """Search for products by keyword."""
        self.locator("#search_product").fill(query)
        self.locator("#submit_search").click()
        self.page.wait_for_url(
            re.compile(r".*/products\?search=.*"),
            wait_until="domcontentloaded",
        )
        self._retry_if_overloaded()
        self.locator(".features_items").wait_for(state="visible")

    def get_visible_product_names(self) -> list[str]:
        """Return names of all products currently rendered in the grid."""
        return [text.strip() for text in self.product_titles.all_inner_texts()]

    def add_first_product_to_cart_and_view_cart(self) -> str:
        """Add the first visible product to cart and navigate via modal to /view_cart."""
        first_card = self.locator(".features_items .single-products").first
        product_name = first_card.locator(".productinfo p").inner_text().strip()
        # Hover reveals .product-overlay cleanly instead of racing with it mid-click.
        first_card.hover()
        first_card.locator(".product-overlay a.add-to-cart").click()

        cart_modal = self.locator("#cartModal")
        cart_modal.wait_for(state="visible")
        cart_modal.locator('a[href="/view_cart"]').click()
        self.page.wait_for_url("**/view_cart", wait_until="domcontentloaded")
        self._retry_if_overloaded()
        return product_name
