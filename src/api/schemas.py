"""Pydantic v2 contract schemas for AutomationExercise REST API responses."""

from __future__ import annotations

from pydantic import BaseModel, ConfigDict, Field


class CategoryUserType(BaseModel):
    """Nested usertype descriptor inside a product category."""

    model_config = ConfigDict(extra="allow")
    usertype: str


class Category(BaseModel):
    """Product category metadata."""

    model_config = ConfigDict(extra="allow")
    usertype: CategoryUserType
    category: str


class ProductItem(BaseModel):
    """Single product entry returned by catalog and search endpoints."""

    model_config = ConfigDict(extra="allow")
    id: int
    name: str = Field(min_length=1)
    price: str = Field(min_length=1)
    brand: str = Field(min_length=1)
    category: Category


class ProductsListResponse(BaseModel):
    """Contract for GET /api/productsList and POST /api/searchProduct."""

    model_config = ConfigDict(extra="allow")
    responseCode: int
    products: list[ProductItem]


class BrandItem(BaseModel):
    """Single brand entry returned by /api/brandsList."""

    model_config = ConfigDict(extra="allow")
    id: int
    brand: str = Field(min_length=1)


class BrandsListResponse(BaseModel):
    """Contract for GET /api/brandsList."""

    model_config = ConfigDict(extra="allow")
    responseCode: int
    brands: list[BrandItem]


class ApiMessageResponse(BaseModel):
    """Generic status + message contract returned by auth/account/error endpoints."""

    model_config = ConfigDict(extra="allow")
    responseCode: int
    message: str = Field(min_length=1)


class UserDetail(BaseModel):
    """User profile fields returned by GET /api/getUserDetailByEmail."""

    model_config = ConfigDict(extra="allow")
    id: int
    name: str
    email: str
    title: str | None = None
    birth_day: str | None = None
    birth_month: str | None = None
    birth_year: str | None = None
    first_name: str | None = None
    last_name: str | None = None
    company: str | None = None
    address1: str | None = None
    address2: str | None = None
    country: str | None = None
    state: str | None = None
    city: str | None = None
    zipcode: str | None = None


class UserDetailResponse(BaseModel):
    """Contract for GET /api/getUserDetailByEmail."""

    model_config = ConfigDict(extra="allow")
    responseCode: int
    user: UserDetail
