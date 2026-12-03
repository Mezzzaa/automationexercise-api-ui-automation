"""Page Object for the Products catalog and search page (/products)."""

from __future__ import annotations

from pages.base_page import BasePage


class ProductsPage(BasePage):
    """Encapsulates product listing, search, and add-to-cart interactions."""

    PATH = "/products"

    def open_products(self) -> None:
        """Open the All Products page."""
        self.open(self.PATH)

    def search(self, query: str) -> None:
        """Search for products by keyword."""
        self.locator("#search_product").fill(query)
        with self.page.expect_navigation(wait_until="domcontentloaded"):
            self.locator("#submit_search").click()
        self.locator(".features_items").wait_for(state="visible")

    def get_visible_product_names(self) -> list[str]:
        """Return names of all products currently rendered in the grid."""
        items = self.locator(".features_items .productinfo p")
        return [items.nth(i).inner_text().strip() for i in range(items.count())]

    def add_first_product_to_cart_and_view_cart(self) -> str:
        """Add the first visible product to cart and navigate via modal to /view_cart."""
        first_card = self.locator(".features_items .single-products").first
        product_name = first_card.locator(".productinfo p").inner_text().strip()
        first_card.locator(".productinfo a.add-to-cart").click()

        cart_modal = self.locator("#cartModal")
        cart_modal.wait_for(state="visible")
        cart_modal.locator('a[href="/view_cart"]').click()
        return product_name
