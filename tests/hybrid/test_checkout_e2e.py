"""End-to-end hybrid checkout and invoice verification tests."""

from __future__ import annotations

from pathlib import Path
import re

from playwright.sync_api import expect
import pytest

from pages.cart_page import CartPage
from pages.checkout_page import CheckoutPage
from pages.login_page import LoginPage
from pages.products_page import ProductsPage
from utils.data_factory import UserPayload, build_test_payment

pytestmark = pytest.mark.hybrid


@pytest.mark.smoke
def test_api_provisioned_user_checkout_and_invoice_download(
    provisioned_user: UserPayload,
    login_page: LoginPage,
    products_page: ProductsPage,
    cart_page: CartPage,
    checkout_page: CheckoutPage,
    tmp_path: Path,
) -> None:
    """Create user via API, complete UI checkout + payment, verify invoice, delete via API."""
    # 1. Authenticate in UI with the API-provisioned user
    login_page.open_login()
    login_page.login(provisioned_user.email, provisioned_user.password)
    expect(login_page.logout_link).to_be_visible()

    # 2. Add a product to cart and proceed to checkout
    products_page.open_products()
    products_page.add_first_product_to_cart_and_view_cart()
    expect(cart_page.cart_rows).to_have_count(1)
    cart_page.proceed_to_checkout()

    # 3. Verify API-provisioned delivery address matches the checkout page
    for expected_detail in (
        provisioned_user.firstname,
        provisioned_user.lastname,
        provisioned_user.company,
        provisioned_user.address1,
        provisioned_user.city,
    ):
        expect(checkout_page.delivery_address).to_contain_text(expected_detail)

    # 4. Place order and submit payment
    checkout_page.place_order(comment="Hybrid E2E checkout verification")
    payment = build_test_payment(cardholder_name=provisioned_user.name)
    checkout_page.submit_payment(
        name_on_card=payment.name_on_card,
        card_number=payment.card_number,
        cvc=payment.cvc,
        expiry_month=payment.expiry_month,
        expiry_year=payment.expiry_year,
    )

    expect(checkout_page.order_placed_heading).to_contain_text(
        re.compile(r"order placed", re.IGNORECASE)
    )

    # 5. Download invoice and verify non-empty file content
    invoice_path = checkout_page.download_invoice(tmp_path)
    assert invoice_path.exists()
    assert invoice_path.name == "invoice.txt"
    invoice_content = invoice_path.read_text(encoding="utf-8", errors="ignore")
    assert len(invoice_content.strip()) > 0
    assert provisioned_user.name in invoice_content
