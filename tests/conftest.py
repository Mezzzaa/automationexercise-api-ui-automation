"""Shared pytest fixtures for API, UI, and Hybrid test layers."""

from __future__ import annotations

from collections.abc import Generator
from pathlib import Path
from typing import Any

import pytest
from playwright.sync_api import Page

from api.client import ApiClient
from api.services import AccountApi, CatalogApi
from pages.cart_page import CartPage
from pages.contact_page import ContactPage
from pages.login_page import LoginPage
from pages.products_page import ProductsPage
from utils.config import settings
from utils.data_factory import UserPayload, build_unique_user


@pytest.fixture(scope="session")
def browser_type_launch_args(browser_type_launch_args: dict[str, Any]) -> dict[str, Any]:
    """Configure Playwright Chromium launch options from environment settings."""
    return {
        **browser_type_launch_args,
        "headless": settings.headless,
        "slow_mo": settings.slow_mo,
    }


@pytest.fixture(scope="session")
def api_client() -> Generator[ApiClient, None, None]:
    """Provide a session-scoped HTTP client for REST API requests."""
    client = ApiClient()
    yield client
    client.close()


@pytest.fixture(scope="session")
def catalog_api(api_client: ApiClient) -> CatalogApi:
    """Provide the product and brand catalog API service."""
    return CatalogApi(api_client)


@pytest.fixture(scope="session")
def account_api(api_client: ApiClient) -> AccountApi:
    """Provide the account management API service."""
    return AccountApi(api_client)


@pytest.fixture
def provisioned_user(account_api: AccountApi) -> Generator[UserPayload, None, None]:
    """Create an isolated test user via API before the test and delete it afterwards."""
    user = build_unique_user()
    create_resp = account_api.create_account(user)
    assert create_resp.response_code == 201, (
        f"Failed to provision user via API: {create_resp.body}"
    )

    try:
        yield user
    finally:
        account_api.delete_account(user.email, user.password)


@pytest.fixture
def configured_page(page: Page) -> Page:
    """Apply consistent default timeouts to Playwright's page fixture."""
    page.set_default_timeout(settings.ui_timeout_ms)
    return page


@pytest.fixture
def login_page(configured_page: Page) -> LoginPage:
    """Provide LoginPage Page Object."""
    return LoginPage(configured_page)


@pytest.fixture
def products_page(configured_page: Page) -> ProductsPage:
    """Provide ProductsPage Page Object."""
    return ProductsPage(configured_page)


@pytest.fixture
def cart_page(configured_page: Page) -> CartPage:
    """Provide CartPage Page Object."""
    return CartPage(configured_page)


@pytest.fixture
def contact_page(configured_page: Page) -> ContactPage:
    """Provide ContactPage Page Object."""
    return ContactPage(configured_page)


@pytest.hookimpl(hookwrapper=True)
def pytest_runtest_makereport(item: pytest.Item, call: pytest.CallInfo[Any]):
    """Capture a screenshot automatically when a UI or hybrid Playwright test fails."""
    outcome = yield
    report = outcome.get_result()

    if report.when == "call" and report.failed:
        page: Page | None = item.funcargs.get("page") or item.funcargs.get("configured_page")
        if page is not None:
            screenshots_dir = Path("reports") / "screenshots"
            screenshots_dir.mkdir(parents=True, exist_ok=True)
            safe_name = item.name.replace("/", "_").replace("[", "_").replace("]", "")
            page.screenshot(path=str(screenshots_dir / f"{safe_name}.png"), full_page=True)
