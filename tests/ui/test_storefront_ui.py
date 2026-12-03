"""Playwright UI end-to-end tests using the Page Object Model."""

from __future__ import annotations

import pytest

from pages.cart_page import CartPage
from pages.contact_page import ContactPage
from pages.login_page import LoginPage
from pages.products_page import ProductsPage


@pytest.mark.ui
@pytest.mark.smoke
def test_search_product_displays_relevant_results(products_page: ProductsPage) -> None:
    """Searching for a known product renders matching items on /products."""
    products_page.open_products()
    products_page.search("Blue Top")

    names = products_page.get_visible_product_names()
    assert len(names) > 0
    assert any("Blue Top" in name for name in names)


@pytest.mark.ui
def test_add_and_remove_product_from_cart(
    products_page: ProductsPage, cart_page: CartPage
) -> None:
    """Adding a product to cart shows it in /view_cart and deleting empties the cart."""
    products_page.open_products()
    added_name = products_page.add_first_product_to_cart_and_view_cart()

    cart_items = cart_page.get_cart_item_names()
    assert added_name in cart_items
    assert cart_page.get_item_count() == 1

    cart_page.remove_first_item()
    cart_page.locator("#empty_cart").wait_for(state="visible")
    assert cart_page.is_cart_empty_visible()


@pytest.mark.ui
def test_contact_us_form_submission(contact_page: ContactPage) -> None:
    """Submitting the Contact Us form shows the confirmation banner."""
    contact_page.open_contact()
    confirmation = contact_page.submit_inquiry(
        name="Portfolio Tester",
        email="portfolio.tester@example.test",
        subject="Automated UI Verification",
        message="Verifying contact form submission and dialog handling.",
    )

    assert "submitted successfully" in confirmation.lower()


@pytest.mark.ui
@pytest.mark.negative
def test_invalid_login_shows_validation_error(login_page: LoginPage) -> None:
    """Invalid credentials display an inline validation error without logging in."""
    login_page.open_login()
    login_page.login("invalid_qa_user@example.test", "wrong-password-123")

    assert not login_page.is_logged_in()
    assert "incorrect" in login_page.get_login_error_message().lower()
