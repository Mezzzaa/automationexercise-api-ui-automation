"""Hybrid API + UI tests combining fast API state management with browser checks."""

from __future__ import annotations

from playwright.sync_api import expect
import pytest

from api.schemas import ApiMessageResponse, ProductsListResponse
from api.services import AccountApi, CatalogApi
from pages.login_page import LoginPage
from pages.products_page import ProductsPage
from utils.data_factory import UserPayload


@pytest.mark.hybrid
@pytest.mark.smoke
def test_api_provisioned_user_can_login_and_logout_via_ui(
    provisioned_user: UserPayload,
    login_page: LoginPage,
) -> None:
    """Provision user via REST API, verify UI login/logout, and tear down via API."""
    login_page.open_login()
    login_page.login(provisioned_user.email, provisioned_user.password)

    expect(login_page.logout_link).to_be_visible()
    expect(login_page.logged_in_banner).to_contain_text(provisioned_user.name)

    login_page.logout()
    expect(login_page.logout_link).to_be_hidden()


@pytest.mark.hybrid
def test_ui_product_search_matches_api_catalog(
    catalog_api: CatalogApi,
    products_page: ProductsPage,
) -> None:
    """Verify UI search results match the backend POST /api/searchProduct response."""
    query = "Top"
    api_resp = catalog_api.search_product(query)
    api_products = ProductsListResponse.model_validate(api_resp.body).products
    expected_names = {item.name.strip() for item in api_products}

    products_page.open_products()
    products_page.search(query)
    expect(products_page.product_titles).to_have_count(len(api_products))
    ui_names = set(products_page.get_visible_product_names())

    assert len(expected_names) > 0
    assert ui_names == expected_names


@pytest.mark.hybrid
def test_api_updated_profile_reflects_on_ui_login(
    account_api: AccountApi,
    provisioned_user: UserPayload,
    login_page: LoginPage,
) -> None:
    """Mutate user name via PUT /api/updateAccount and confirm UI reflects the change."""
    updated_name = "Updated Hybrid User"
    payload = provisioned_user.to_form_data()
    payload["name"] = updated_name

    update_resp = account_api.update_account(payload)
    parsed = ApiMessageResponse.model_validate(update_resp.body)
    assert parsed.responseCode == 200

    login_page.open_login()
    login_page.login(provisioned_user.email, provisioned_user.password)

    expect(login_page.logout_link).to_be_visible()
    expect(login_page.logged_in_banner).to_contain_text(updated_name)
