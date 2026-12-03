"""Shared pytest fixtures for REST API tests."""

from __future__ import annotations

from collections.abc import Generator

import pytest

from api.client import ApiClient
from api.services import AccountApi, CatalogApi
from utils.data_factory import UserPayload, build_unique_user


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
