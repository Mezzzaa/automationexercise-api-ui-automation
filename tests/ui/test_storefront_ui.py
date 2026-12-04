"""Playwright UI end-to-end tests using the Page Object Model."""

from __future__ import annotations

import re

from playwright.sync_api import expect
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

    expect(products_page.product_titles).not_to_have_count(0)
    expect(products_page.product_titles.filter(has_text="Blue Top").first).to_be_visible()


@pytest.mark.ui
def test_add_and_remove_product_from_cart(
    products_page: ProductsPage, cart_page: CartPage
) -> None:
    """Adding a product to cart shows it in /view_cart and deleting empties the cart."""
    products_page.open_products()
    added_name = products_page.add_first_product_to_cart_and_view_cart()

    expect(cart_page.cart_rows).to_have_count(1)
    expect(cart_page.cart_item_links).to_have_text([added_name])

    cart_page.remove_first_item()
    expect(cart_page.empty_cart_banner).to_be_visible()


@pytest.mark.ui
def test_contact_us_form_submission(contact_page: ContactPage) -> None:
    """Submitting the Contact Us form shows the confirmation banner."""
    contact_page.open_contact()
    contact_page.submit_inquiry(
        name="Portfolio Tester",
        email="portfolio.tester@example.test",
        subject="Automated UI Verification",
        message="Verifying contact form submission and dialog handling.",
    )

    expect(contact_page.success_banner).to_be_visible()
    expect(contact_page.success_banner).to_contain_text(
        re.compile(r"submitted successfully", re.IGNORECASE)
    )


@pytest.mark.ui
@pytest.mark.negative
def test_invalid_login_shows_validation_error(login_page: LoginPage) -> None:
    """Invalid credentials display an inline validation error without logging in."""
    login_page.open_login()
    login_page.login("invalid_qa_user@example.test", "wrong-password-123")

    expect(login_page.logout_link).to_be_hidden()
    expect(login_page.login_error).to_contain_text(
        re.compile(r"incorrect", re.IGNORECASE)
    )
