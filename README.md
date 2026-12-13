# AutomationExercise — API + UI Hybrid Test Automation Framework

[![AutomationExercise API + UI Hybrid Suite](https://github.com/Mezzzaa/automationexercise-api-ui-automation/actions/workflows/tests.yml/badge.svg)](https://github.com/Mezzzaa/automationexercise-api-ui-automation/actions/workflows/tests.yml)
![Python](https://img.shields.io/badge/Python-3.13%2B-blue)
![Pytest](https://img.shields.io/badge/Pytest-API%20%2B%20UI-green)
![Playwright](https://img.shields.io/badge/Playwright-Chromium-45ba4b)

A portfolio-ready **API + UI Hybrid Test Automation Framework** built with **Python, Pytest, Requests, Pydantic, and Playwright**, targeting [automationexercise.com](https://automationexercise.com).

Designed to demonstrate production-style QA engineering practices: layered architecture, contract/schema validation, isolated API-driven test data provisioning, Page Object Model (POM), HTML reporting with failure screenshots, and GitHub Actions CI/CD.

---

## Architecture & Engineering Highlights

- **Hybrid Testing Strategy:** Uses REST API calls (`POST /api/createAccount`, `PUT /api/updateAccount`, `DELETE /api/deleteAccount`) for fast, deterministic test-data setup and teardown while reserving Playwright browser sessions for user-facing verification.
- **Layered Separation of Concerns:**
  - `src/api/` — Reusable `requests.Session` HTTP client (`ApiClient`), domain service wrappers (`CatalogApi`, `AccountApi`), and **Pydantic v2** contract schemas (`ProductsListResponse`, `BrandsListResponse`, `UserDetailResponse`, `ApiMessageResponse`).
  - `src/pages/` — Playwright **Page Object Model** (`BasePage`, `LoginPage`, `ProductsPage`, `CartPage`, `CheckoutPage`, `ContactPage`) encapsulating locators and page actions.
  - **Ad-Overlay Resilience:** `configured_page` aborts third-party ad requests (`#google_vignette`) via Playwright route interception so checkout/navigation flows stay deterministic in CI.
  - `src/utils/` — Environment-driven configuration (`Settings`) and UUID-backed unique payload generation (`build_unique_user`) so test runs never collide.
- **Beyond Happy-Path Testing:** Covers positive CRUD workflows, parameterized search checks, HTTP method validation (`405`), missing parameter errors (`400`), unknown user handling (`404`), and invalid UI login feedback.
- **Observability & CI/CD:** Generates self-contained HTML reports (`reports/report.html`), captures full-page screenshots (`reports/screenshots/`) and Playwright traces (`test-results/`, open with `uv run playwright show-trace <trace.zip>`) automatically on UI failures, and runs **Ruff** lint/format checks plus the full test suite via **GitHub Actions** using a pinned `uv.lock`, uploading reports and failure artifacts. The GDPR consent banner is dismissed by a Playwright `add_locator_handler`, and the UI layer uses no fixed sleeps.

---

## Project Structure

```text
automationexercise-api-ui-automation/
├── .github/workflows/
│   └── tests.yml                     # CI pipeline (Pytest + headless Chromium + report artifact)
├── src/
│   ├── api/
│   │   ├── client.py                 # Session-based HTTP client & normalized ApiResponse
│   │   ├── schemas.py                # Pydantic v2 response contract models
│   │   └── services.py               # CatalogApi & AccountApi endpoint wrappers
│   ├── pages/
│   │   ├── base_page.py              # BasePage with navigation & overload retry
│   │   ├── cart_page.py              # Shopping cart POM (/view_cart)
│   │   ├── checkout_page.py          # Checkout, payment & invoice download POM (/checkout, /payment)
│   │   ├── contact_page.py           # Contact Us form & alert dialog POM (/contact_us)
│   │   ├── login_page.py             # Login / Logout POM (/login)
│   │   └── products_page.py          # Catalog search & add-to-cart POM (/products)
│   └── utils/
│       ├── config.py                 # .env-backed immutable Settings
│       └── data_factory.py           # Collision-free UserPayload generator
├── tests/
│   ├── conftest.py                   # API clients, POM fixtures, consent handler, auto-cleanup & failure screenshots
│   ├── api/
│   │   ├── test_catalog_api.py       # APIs 1–6 (products, brands, search, negative cases)
│   │   └── test_account_api.py       # APIs 7–14 (login verification & full account CRUD)
│   ├── ui/
│   │   └── test_storefront_ui.py     # Pure Playwright UI E2E scenarios
│   └── hybrid/
│       ├── test_api_ui_hybrid.py     # API setup/mutation -> UI verification -> API teardown
│       └── test_checkout_e2e.py      # Full E2E checkout, payment & invoice file verification
├── .env.example
├── pyproject.toml
├── pytest.ini
└── uv.lock
```

---

## Test Coverage Matrix

| Layer | Marker | Covered Scenarios |
| :--- | :--- | :--- |
| **REST API** | `api` | Products & brands schema validation, parameterized product search, missing parameter (`400`), unsupported HTTP methods (`405`), login verification (`200`/`400`/`404`/`405`), full account lifecycle (`Create -> Get -> Update -> Verify -> Delete -> 404`) |
| **Browser UI** | `ui` | Product search rendering, add-to-cart & remove-from-cart empty state, Contact Us form + JS confirm dialog handling, invalid login validation error |
| **Hybrid** | `hybrid` | API-provisioned user UI login/logout + API teardown, UI search results cross-verified against `POST /api/searchProduct`, API profile update (`PUT /api/updateAccount`) reflected in UI session, and full E2E checkout + payment + `invoice.txt` verification |

---

## Local Setup & Running Tests

### 1. Install dependencies from the lockfile with [uv](https://docs.astral.sh/uv/)

```bash
uv sync --locked
```

### 2. Install Playwright Chromium

```bash
uv run playwright install chromium
```

### 3. Configure environment (optional)

```bash
cp .env.example .env
```

### 4. Lint & format checks (Ruff)

```bash
uv run ruff check .
uv run ruff format --check .
```

### 5. Run tests

```bash
# Run the full API + UI + Hybrid suite (parallelized via pytest-xdist `-n auto`)
uv run pytest

# Run by layer / marker
uv run pytest -m api
uv run pytest -m ui
uv run pytest -m hybrid
uv run pytest -m smoke
uv run pytest -m negative

# Run UI & Hybrid tests sequentially in a visible browser window (optional slow-mo in ms)
uv run pytest -m "ui or hybrid" -n 0 --headed --slowmo 200
```

> **Windows Note:** If Windows Application Control blocks `.venv\Scripts\pytest.exe`, invoke Python as a module instead:
> ```powershell
> uv run python -m pytest
> ```

After execution, open `reports/report.html` in any browser to view the self-contained test report.
