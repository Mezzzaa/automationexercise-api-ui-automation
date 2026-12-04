"""Shared pytest fixtures for API, UI, and Hybrid test layers."""

from __future__ import annotations

from collections.abc import Generator
import logging
from pathlib import Path
from typing import Any

import pytest
from playwright.sync_api import Page, expect

from api.client import ApiClient
from api.services import AccountApi, CatalogApi
from pages.cart_page import CartPage
from pages.checkout_page import CheckoutPage
from pages.contact_page import ContactPage
from pages.login_page import LoginPage
from pages.products_page import ProductsPage
from utils.config import settings
from utils.data_factory import UserPayload, build_unique_user

logger = logging.getLogger(__name__)


@pytest.fixture(scope="session")
def browser_type_launch_args(
    browser_type_launch_args: dict[str, Any],
    pytestconfig: pytest.Config,
) -> dict[str, Any]:
    """Configure Chromium launch options; CLI flags (--headed, --slowmo) override .env."""
    headed_cli = bool(pytestconfig.getoption("--headed", default=False))
    slowmo_cli = pytestconfig.getoption("--slowmo", default=0) or 0
    return {
        **browser_type_launch_args,
        "headless": False if headed_cli else settings.headless,
        "slow_mo": slowmo_cli or settings.slow_mo,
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
        try:
            account_api.delete_account(user.email, user.password)
        except Exception as exc:  # pragma: no cover - best-effort cleanup
            logger.warning("Best-effort user cleanup failed for %s: %s", user.email, exc)


@pytest.fixture
def configured_page(page: Page) -> Page:
    """Apply default timeouts and block third-party ad overlays (e.g. #google_vignette)."""
    expect.set_options(timeout=settings.ui_timeout_ms)
    page.set_default_timeout(settings.ui_timeout_ms)
    for ad_pattern in (
        "**/*googlesyndication.com/**",
        "**/*doubleclick.net/**",
        "**/*googleadservices.com/**",
        "**/*adservice.google*/**",
    ):
        page.route(ad_pattern, lambda route: route.abort())
    # Playwright clicks the GDPR consent button whenever it appears and blocks an
    # action or assertion, so no page object needs "if visible, click" checks.
    page.add_locator_handler(
        page.locator("button.fc-cta-consent").first,
        lambda consent_button: consent_button.click(),
    )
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
def checkout_page(configured_page: Page) -> CheckoutPage:
    """Provide CheckoutPage Page Object."""
    return CheckoutPage(configured_page)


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
            try:
                page.screenshot(
                    path=str(screenshots_dir / f"{safe_name}.png"),
                    full_page=True,
                    animations="disabled",
                    timeout=5000,
                )
            except Exception as exc:  # pragma: no cover - never abort pytest on screenshot failure
                logger.warning("Could not capture failure screenshot for %s: %s", item.name, exc)
