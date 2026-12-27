"""REST API contract and negative tests for AutomationExercise catalog endpoints."""

from __future__ import annotations

import pytest

from api.schemas import ApiMessageResponse, BrandsListResponse, ProductsListResponse
from api.services import CatalogApi

pytestmark = pytest.mark.api


@pytest.mark.smoke
def test_get_products_list_matches_schema(catalog_api: CatalogApi) -> None:
    """API 1: GET /api/productsList returns HTTP 200 and valid product schema."""
    response = catalog_api.get_products_list()

    assert response.http_status == 200
    parsed = ProductsListResponse.model_validate(response.body)
    assert parsed.responseCode == 200
    assert len(parsed.products) > 0


@pytest.mark.xfail(
    reason="Site bug #8: JSON is sent with Content-Type text/html",
    raises=AssertionError,
    strict=True,
)
def test_get_products_list_content_type_is_json(catalog_api: CatalogApi) -> None:
    """API 1: GET /api/productsList labels its JSON body as application/json."""
    response = catalog_api.get_products_list()

    assert response.http_status == 200
    assert response.headers["Content-Type"].startswith("application/json")


@pytest.mark.negative
def test_post_products_list_returns_method_not_supported(catalog_api: CatalogApi) -> None:
    """API 2: POST /api/productsList rejects unsupported HTTP method with 405."""
    response = catalog_api.post_products_list()

    assert response.http_status == 200
    parsed = ApiMessageResponse.model_validate(response.body)
    assert parsed.responseCode == 405
    assert "not supported" in parsed.message.lower()


@pytest.mark.smoke
def test_get_brands_list_matches_schema(catalog_api: CatalogApi) -> None:
    """API 3: GET /api/brandsList returns HTTP 200 and valid brand schema."""
    response = catalog_api.get_brands_list()

    assert response.http_status == 200
    parsed = BrandsListResponse.model_validate(response.body)
    assert parsed.responseCode == 200
    assert len(parsed.brands) > 0


@pytest.mark.negative
def test_put_brands_list_returns_method_not_supported(catalog_api: CatalogApi) -> None:
    """API 4: PUT /api/brandsList rejects unsupported HTTP method with 405."""
    response = catalog_api.put_brands_list()

    assert response.http_status == 200
    parsed = ApiMessageResponse.model_validate(response.body)
    assert parsed.responseCode == 405
    assert "not supported" in parsed.message.lower()


@pytest.mark.parametrize("keyword", ["top", "tshirt", "jeans"])
def test_search_product_returns_matching_items(catalog_api: CatalogApi, keyword: str) -> None:
    """API 5: POST /api/searchProduct returns matching catalog entries."""
    response = catalog_api.search_product(keyword)

    assert response.http_status == 200
    parsed = ProductsListResponse.model_validate(response.body)
    assert parsed.responseCode == 200
    assert len(parsed.products) > 0


@pytest.mark.negative
def test_search_product_without_parameter_returns_400(catalog_api: CatalogApi) -> None:
    """API 6: POST /api/searchProduct without search_product returns 400."""
    response = catalog_api.search_product_raw()

    assert response.http_status == 200
    parsed = ApiMessageResponse.model_validate(response.body)
    assert parsed.responseCode == 400
    assert "search_product" in parsed.message.lower()
