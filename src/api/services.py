"""Domain-oriented API service classes for AutomationExercise endpoints."""

from __future__ import annotations

from typing import Any

from api.client import ApiClient, ApiResponse
from utils.data_factory import UserPayload


class CatalogApi:
    """Service wrapper for product and brand catalog endpoints."""

    def __init__(self, client: ApiClient) -> None:
        self.client = client

    def get_products_list(self) -> ApiResponse:
        """API 1: GET /api/productsList."""
        return self.client.get("/api/productsList")

    def post_products_list(self) -> ApiResponse:
        """API 2: POST /api/productsList (unsupported method negative case)."""
        return self.client.post("/api/productsList")

    def get_brands_list(self) -> ApiResponse:
        """API 3: GET /api/brandsList."""
        return self.client.get("/api/brandsList")

    def put_brands_list(self) -> ApiResponse:
        """API 4: PUT /api/brandsList (unsupported method negative case)."""
        return self.client.put("/api/brandsList")

    def search_product(self, query: str) -> ApiResponse:
        """API 5: POST /api/searchProduct with search_product parameter."""
        return self.client.post("/api/searchProduct", data={"search_product": query})

    def search_product_raw(self, payload: dict[str, Any] | None = None) -> ApiResponse:
        """API 6: POST /api/searchProduct with arbitrary/missing parameters."""
        return self.client.post("/api/searchProduct", data=payload)


class AccountApi:
    """Service wrapper for user registration, login verification, and account CRUD."""

    def __init__(self, client: ApiClient) -> None:
        self.client = client

    def verify_login(self, email: str, password: str) -> ApiResponse:
        """API 7 / 10: POST /api/verifyLogin with email and password."""
        return self.client.post(
            "/api/verifyLogin",
            data={"email": email, "password": password},
        )

    def verify_login_raw(self, payload: dict[str, Any] | None = None) -> ApiResponse:
        """API 8: POST /api/verifyLogin with arbitrary/missing parameters."""
        return self.client.post("/api/verifyLogin", data=payload)

    def delete_verify_login(self) -> ApiResponse:
        """API 9: DELETE /api/verifyLogin (unsupported method negative case)."""
        return self.client.delete("/api/verifyLogin")

    def create_account(self, user: UserPayload) -> ApiResponse:
        """API 11: POST /api/createAccount."""
        return self.client.post("/api/createAccount", data=user.to_form_data())

    def delete_account(self, email: str, password: str) -> ApiResponse:
        """API 12: DELETE /api/deleteAccount."""
        return self.client.delete(
            "/api/deleteAccount",
            data={"email": email, "password": password},
        )

    def update_account(self, payload: dict[str, Any]) -> ApiResponse:
        """API 13: PUT /api/updateAccount."""
        return self.client.put("/api/updateAccount", data=payload)

    def get_user_detail_by_email(self, email: str) -> ApiResponse:
        """API 14: GET /api/getUserDetailByEmail."""
        return self.client.get("/api/getUserDetailByEmail", params={"email": email})
