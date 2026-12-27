# Test Cases: AutomationExercise API + UI

Written test cases for the automated suite in this repo. Each case links to the pytest test that automates it, so you can trace a requirement to its test and back.

- **System under test:** https://automationexercise.com (UI) and its public REST API (`/api/*`)
- **Total:** 22 automated test cases (14 API, 4 UI, 4 hybrid)
- **Markers:** `api`, `ui`, `hybrid` (layer, set per file with `pytestmark`), `smoke` (critical path), `negative` (error handling)
- **Run a subset:** `pytest -m smoke`, `pytest -m "api and negative"`, `pytest -m hybrid`

> **Note on the API's status codes.** This API always returns **HTTP 200** and puts the real result in a `responseCode` field in the JSON body. Every API case below checks both: HTTP status 200, then the `responseCode` that matters. Spotting this quirk is part of the test design, because asserting only the HTTP status would let every negative case pass by mistake.

## Summary

| ID | Title | Layer | Markers | Automated test |
|---|---|---|---|---|
| TC-API-01 | Get all products list | API | smoke | `tests/api/test_catalog_api.py::test_get_products_list_matches_schema` |
| TC-API-02 | POST to products list is rejected | API | negative | `tests/api/test_catalog_api.py::test_post_products_list_returns_method_not_supported` |
| TC-API-03 | Get all brands list | API | smoke | `tests/api/test_catalog_api.py::test_get_brands_list_matches_schema` |
| TC-API-04 | PUT to brands list is rejected | API | negative | `tests/api/test_catalog_api.py::test_put_brands_list_returns_method_not_supported` |
| TC-API-05 | Search product by keyword ("top", "tshirt", "jeans") | API | (parametrized x3) | `tests/api/test_catalog_api.py::test_search_product_returns_matching_items` |
| TC-API-06 | Search product without the search parameter | API | negative | `tests/api/test_catalog_api.py::test_search_product_without_parameter_returns_400` |
| TC-API-07 | Verify login with valid credentials | API | | `tests/api/test_account_api.py::test_verify_login_with_valid_credentials` |
| TC-API-08 | Verify login without email | API | negative | `tests/api/test_account_api.py::test_verify_login_missing_email_returns_400` |
| TC-API-09 | DELETE to verify login is rejected | API | negative | `tests/api/test_account_api.py::test_delete_verify_login_returns_405` |
| TC-API-10 | Verify login with invalid credentials | API | negative | `tests/api/test_account_api.py::test_verify_login_with_invalid_credentials_returns_404` |
| TC-API-11 | Account CRUD lifecycle (create, read, update, delete) | API | smoke | `tests/api/test_account_api.py::test_account_crud_lifecycle` |
| TC-API-12 | Products list Content-Type is JSON (known bug) | API | xfail | `tests/api/test_catalog_api.py::test_get_products_list_content_type_is_json` |
| TC-UI-01 | Search product shows relevant results | UI | smoke | `tests/ui/test_storefront_ui.py::test_search_product_displays_relevant_results` |
| TC-UI-02 | Add product to cart, then remove it | UI | | `tests/ui/test_storefront_ui.py::test_add_and_remove_product_from_cart` |
| TC-UI-03 | Submit the Contact Us form | UI | | `tests/ui/test_storefront_ui.py::test_contact_us_form_submission` |
| TC-UI-04 | Login with invalid credentials shows an error | UI | negative | `tests/ui/test_storefront_ui.py::test_invalid_login_shows_validation_error` |
| TC-HYB-01 | API-created user can log in and log out in the UI | Hybrid | smoke | `tests/hybrid/test_api_ui_hybrid.py::test_api_provisioned_user_can_login_and_logout_via_ui` |
| TC-HYB-02 | UI search results match the API search results | Hybrid | | `tests/hybrid/test_api_ui_hybrid.py::test_ui_product_search_matches_api_catalog` |
| TC-HYB-03 | Name changed via API shows in the UI after login | Hybrid | | `tests/hybrid/test_api_ui_hybrid.py::test_api_updated_profile_reflects_on_ui_login` |
| TC-HYB-04 | Checkout, payment and invoice download for an API-created user | Hybrid | smoke | `tests/hybrid/test_checkout_e2e.py::test_api_provisioned_user_checkout_and_invoice_download` |

TC-API-05 runs 3 times (one per keyword), so 20 test cases produce 22 pytest results. One of them, TC-API-12, is an expected failure (`xfail`) because of a known site bug.

## Shared preconditions

- **PRE-1 (API client):** a session-scoped HTTP client pointed at `BASE_URL` (default `https://automationexercise.com`).
- **PRE-2 (provisioned user):** a unique user is created with `POST /api/createAccount` before the test and deleted with `DELETE /api/deleteAccount` afterwards, even if the test fails (`provisioned_user` fixture). Unique email per run keeps tests independent and safe for parallel runs with pytest-xdist.
- **PRE-3 (browser page):** a Playwright page with default timeouts set, ad domains blocked, and the cookie consent dialog dismissed automatically whenever it appears (`configured_page` fixture).

---

## API test cases

### TC-API-01: Get all products list
- **Markers:** api, smoke
- **Preconditions:** PRE-1
- **Steps:**
  1. Send `GET /api/productsList`.
- **Expected result:**
  - HTTP status 200 and `responseCode` 200.
  - Body matches the products schema (validated with Pydantic).
  - The products list is not empty.

### TC-API-02: POST to products list is rejected
- **Markers:** api, negative
- **Preconditions:** PRE-1
- **Steps:**
  1. Send `POST /api/productsList`.
- **Expected result:** `responseCode` 405 and the message contains "not supported".

### TC-API-03: Get all brands list
- **Markers:** api, smoke
- **Preconditions:** PRE-1
- **Steps:**
  1. Send `GET /api/brandsList`.
- **Expected result:**
  - HTTP status 200 and `responseCode` 200.
  - Body matches the brands schema.
  - The brands list is not empty.

### TC-API-04: PUT to brands list is rejected
- **Markers:** api, negative
- **Preconditions:** PRE-1
- **Steps:**
  1. Send `PUT /api/brandsList`.
- **Expected result:** `responseCode` 405 and the message contains "not supported".

### TC-API-05: Search product by keyword
- **Markers:** api (parametrized)
- **Test data:** `top`, `tshirt`, `jeans`
- **Preconditions:** PRE-1
- **Steps:**
  1. Send `POST /api/searchProduct` with form field `search_product=<keyword>`.
- **Expected result:**
  - HTTP status 200 and `responseCode` 200.
  - Body matches the products schema and at least one product is returned.

### TC-API-06: Search product without the search parameter
- **Markers:** api, negative
- **Preconditions:** PRE-1
- **Steps:**
  1. Send `POST /api/searchProduct` with no `search_product` field.
- **Expected result:** `responseCode` 400 and the message mentions `search_product`.

### TC-API-07: Verify login with valid credentials
- **Markers:** api
- **Preconditions:** PRE-1, PRE-2
- **Steps:**
  1. Send `POST /api/verifyLogin` with the provisioned user's email and password.
- **Expected result:** HTTP 200, `responseCode` 200 and the message contains "user exists".

### TC-API-08: Verify login without email
- **Markers:** api, negative
- **Preconditions:** PRE-1
- **Steps:**
  1. Send `POST /api/verifyLogin` with only a `password` field.
- **Expected result:** `responseCode` 400 and the message contains "email or password".

### TC-API-09: DELETE to verify login is rejected
- **Markers:** api, negative
- **Preconditions:** PRE-1
- **Steps:**
  1. Send `DELETE /api/verifyLogin`.
- **Expected result:** `responseCode` 405 and the message contains "not supported".

### TC-API-10: Verify login with invalid credentials
- **Markers:** api, negative
- **Preconditions:** PRE-1
- **Test data:** email `nonexistent_qa_user@example.test`, password `wrong-pass`
- **Steps:**
  1. Send `POST /api/verifyLogin` with the unknown credentials.
- **Expected result:** `responseCode` 404 and the message contains "not found".

### TC-API-11: Account CRUD lifecycle
- **Markers:** api, smoke
- **Preconditions:** PRE-1. The test builds its own unique user (prefix `crud`) and cleans it up itself.
- **Steps:**
  1. Create the account with `POST /api/createAccount`.
  2. Get the user with `GET /api/getUserDetailByEmail`.
  3. Update `city` to "Austin" and `company` to "Updated QA Labs" with `PUT /api/updateAccount`.
  4. Get the user again.
  5. Delete the account with `DELETE /api/deleteAccount` (always runs, in a `finally` block).
  6. Get the user once more.
- **Expected result:**
  1. `responseCode` 201, message contains "created".
  2. `responseCode` 200; returned email and name match the created user.
  3. `responseCode` 200, message contains "updated".
  4. City is "Austin" and company is "Updated QA Labs" (the update was saved).
  5. `responseCode` 200, message contains "deleted".
  6. `responseCode` 404 (the account is gone).

### TC-API-12: Products list Content-Type is JSON
- **Markers:** api, xfail (strict)
- **Preconditions:** PRE-1
- **Steps:**
  1. Send `GET /api/productsList`.
  2. Read the `Content-Type` response header.
- **Expected result:** HTTP status 200 and `Content-Type` starts with `application/json`.
- **Actual result:** `Content-Type` is `text/html; charset=utf-8`, although the body is JSON.
- **Status:** known site bug, [issue #8](https://github.com/Mezzzaa/automationexercise-api-ui-automation/issues/8). Found by manual testing in Postman. The strict `xfail` makes the run fail if the site fixes the bug, as a reminder to remove the mark.

---

## UI test cases

### TC-UI-01: Search product shows relevant results
- **Markers:** ui, smoke
- **Preconditions:** PRE-3
- **Steps:**
  1. Open `/products`.
  2. Search for "Blue Top".
- **Expected result:** at least one product card is shown, and a card titled "Blue Top" is visible.

### TC-UI-02: Add product to cart, then remove it
- **Markers:** ui
- **Preconditions:** PRE-3, empty cart (new browser context)
- **Steps:**
  1. Open `/products`.
  2. Add the first product to the cart and open the cart (`/view_cart`).
  3. Remove the item.
- **Expected result:**
  - After step 2: the cart has exactly 1 row, and its name matches the product that was added.
  - After step 3: the "Cart is empty" message is visible.

### TC-UI-03: Submit the Contact Us form
- **Markers:** ui
- **Preconditions:** PRE-3
- **Test data:** name "Portfolio Tester", email `portfolio.tester@example.test`, subject "Automated UI Verification", a short message
- **Steps:**
  1. Open the Contact Us page.
  2. Fill in name, email, subject and message.
  3. Click Submit and accept the browser confirmation dialog.
- **Expected result:** a success banner is visible and contains "submitted successfully".

### TC-UI-04: Login with invalid credentials shows an error
- **Markers:** ui, negative
- **Preconditions:** PRE-3
- **Test data:** email `invalid_qa_user@example.test`, password `wrong-password-123`
- **Steps:**
  1. Open the Signup / Login page.
  2. Log in with the invalid credentials.
- **Expected result:** an error containing "incorrect" is shown, and the Logout link is not shown (the user is not logged in).

---

## Hybrid (API + UI) test cases

These cases use the API for fast, reliable setup and teardown, and the browser only for the behaviour under test.

### TC-HYB-01: API-created user can log in and log out in the UI
- **Markers:** hybrid, smoke
- **Preconditions:** PRE-2, PRE-3
- **Steps:**
  1. Open the Signup / Login page.
  2. Log in with the provisioned user's email and password.
  3. Click Logout.
- **Expected result:**
  - After step 2: the Logout link is visible and the "Logged in as" banner shows the user's name.
  - After step 3: the Logout link is hidden.
- **Cleanup:** user deleted via API (PRE-2).

### TC-HYB-02: UI search results match the API search results
- **Markers:** hybrid
- **Preconditions:** PRE-1, PRE-3
- **Test data:** query "Top"
- **Steps:**
  1. Send `POST /api/searchProduct` with `search_product=Top` and collect the product names.
  2. Open `/products` and search for "Top".
  3. Collect the names of the products shown.
- **Expected result:** the UI shows the same number of products as the API returned, and the set of names is identical (API is the source of truth for the UI).

### TC-HYB-03: Name changed via API shows in the UI after login
- **Markers:** hybrid
- **Preconditions:** PRE-2, PRE-3
- **Steps:**
  1. Change the user's name to "Updated Hybrid User" with `PUT /api/updateAccount`.
  2. Open the Signup / Login page and log in as that user.
- **Expected result:**
  - Step 1: `responseCode` 200.
  - Step 2: the Logout link is visible and the "Logged in as" banner shows "Updated Hybrid User".
- **Cleanup:** user deleted via API (PRE-2).

### TC-HYB-04: Checkout, payment and invoice download for an API-created user
- **Markers:** hybrid, smoke
- **Preconditions:** PRE-2, PRE-3
- **Test data:** test card details from `build_test_payment` (not a real card)
- **Steps:**
  1. Log in through the UI as the provisioned user.
  2. Open `/products`, add the first product to the cart and open the cart.
  3. Click Proceed To Checkout.
  4. Check the delivery address block.
  5. Add an order comment and click Place Order.
  6. Enter card details and confirm payment.
  7. Click Download Invoice.
- **Expected result:**
  - Step 1: Logout link visible.
  - Step 2: cart has exactly 1 row.
  - Step 4: delivery address contains the user's first name, last name, company, address line 1 and city (the data created via API).
  - Step 6: "Order Placed" heading is shown.
  - Step 7: `invoice.txt` is downloaded, is not empty, and contains the user's name.
- **Cleanup:** user deleted via API (PRE-2).

---

## Coverage notes

What this suite covers well: catalog and account API contracts, wrong HTTP methods, missing parameters, invalid credentials, and the main buyer journey (search, cart, checkout, payment, invoice).

Known gaps, good candidates for the next test cases:
- Register a new user through the UI signup form (currently only done via API).
- Register with an email that already exists (negative).
- Product quantity in cart (add 4 of one product, check quantity and total).
- Boundary cases on the contact form (empty required fields, invalid email format).
- Subscription form in the footer.
