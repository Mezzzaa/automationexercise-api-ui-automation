"""REST API tests for user registration, authentication, and CRUD lifecycle."""

from __future__ import annotations

import pytest

from api.schemas import ApiMessageResponse, UserDetailResponse
from api.services import AccountApi
from utils.data_factory import UserPayload, build_unique_user


@pytest.mark.api
@pytest.mark.smoke
def test_account_crud_lifecycle(account_api: AccountApi) -> None:
    """APIs 11-14: Create -> Get -> Update -> Verify -> Delete -> Confirm 404."""
    user = build_unique_user(prefix="crud")

    # 1. Create account
    created = account_api.create_account(user)
    assert created.http_status == 200
    created_body = ApiMessageResponse.model_validate(created.body)
    assert created_body.responseCode == 201
    assert "created" in created_body.message.lower()

    try:
        # 2. Retrieve created user detail
        fetched = account_api.get_user_detail_by_email(user.email)
        fetched_body = UserDetailResponse.model_validate(fetched.body)
        assert fetched_body.responseCode == 200
        assert fetched_body.user.email == user.email
        assert fetched_body.user.name == user.name

        # 3. Update account fields
        updated_payload = user.to_form_data()
        updated_payload["city"] = "Austin"
        updated_payload["company"] = "Updated QA Labs"
        updated = account_api.update_account(updated_payload)
        updated_body = ApiMessageResponse.model_validate(updated.body)
        assert updated_body.responseCode == 200
        assert "updated" in updated_body.message.lower()

        # 4. Confirm persistence via GET
        refetched = account_api.get_user_detail_by_email(user.email)
        refetched_body = UserDetailResponse.model_validate(refetched.body)
        assert refetched_body.user.city == "Austin"
        assert refetched_body.user.company == "Updated QA Labs"
    finally:
        # 5. Always delete the account; assertions stay outside `finally` so a
        # cleanup failure can never hide the original test failure.
        deleted = account_api.delete_account(user.email, user.password)

    # 6. Verify the delete response (only reached if steps 2-4 passed)
    deleted_body = ApiMessageResponse.model_validate(deleted.body)
    assert deleted_body.responseCode == 200
    assert "deleted" in deleted_body.message.lower()

    # 7. Confirm deleted account is no longer found
    after_delete = account_api.get_user_detail_by_email(user.email)
    after_delete_body = ApiMessageResponse.model_validate(after_delete.body)
    assert after_delete_body.responseCode == 404


@pytest.mark.api
def test_verify_login_with_valid_credentials(
    account_api: AccountApi, provisioned_user: UserPayload
) -> None:
    """API 7: POST /api/verifyLogin succeeds for an existing user."""
    response = account_api.verify_login(provisioned_user.email, provisioned_user.password)

    assert response.http_status == 200
    parsed = ApiMessageResponse.model_validate(response.body)
    assert parsed.responseCode == 200
    assert "user exists" in parsed.message.lower()


@pytest.mark.api
@pytest.mark.negative
def test_verify_login_with_invalid_credentials_returns_404(account_api: AccountApi) -> None:
    """API 10: POST /api/verifyLogin returns 404 for unknown credentials."""
    response = account_api.verify_login("nonexistent_qa_user@example.test", "wrong-pass")

    assert response.http_status == 200
    parsed = ApiMessageResponse.model_validate(response.body)
    assert parsed.responseCode == 404
    assert "not found" in parsed.message.lower()


@pytest.mark.api
@pytest.mark.negative
def test_verify_login_missing_email_returns_400(account_api: AccountApi) -> None:
    """API 8: POST /api/verifyLogin without email parameter returns 400."""
    response = account_api.verify_login_raw({"password": "some-password"})

    assert response.http_status == 200
    parsed = ApiMessageResponse.model_validate(response.body)
    assert parsed.responseCode == 400
    assert "email or password" in parsed.message.lower()


@pytest.mark.api
@pytest.mark.negative
def test_delete_verify_login_returns_405(account_api: AccountApi) -> None:
    """API 9: DELETE /api/verifyLogin rejects unsupported HTTP method with 405."""
    response = account_api.delete_verify_login()

    assert response.http_status == 200
    parsed = ApiMessageResponse.model_validate(response.body)
    assert parsed.responseCode == 405
    assert "not supported" in parsed.message.lower()
