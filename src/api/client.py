"""Reusable HTTP session wrapper with structured logging and JSON parsing."""

from __future__ import annotations

from collections.abc import Mapping
from dataclasses import dataclass
import logging
import time
from typing import Any

import requests

from utils.config import settings

logger = logging.getLogger(__name__)


@dataclass(frozen=True)
class ApiResponse:
    """Normalized HTTP + parsed JSON response returned by ApiClient."""

    http_status: int
    body: dict[str, Any]
    raw_text: str
    elapsed_ms: float
    headers: Mapping[str, str]

    @property
    def response_code(self) -> int | None:
        """Return AutomationExercise's embedded JSON responseCode when present."""
        code = self.body.get("responseCode")
        return int(code) if code is not None else None


class ApiClient:
    """Thin, stateful requests.Session wrapper for REST API calls."""

    def __init__(
        self,
        base_url: str = settings.base_url,
        timeout: int = settings.api_timeout,
    ) -> None:
        self.base_url = base_url.rstrip("/")
        self.timeout = timeout
        self.session = requests.Session()
        self.session.headers.update(
            {
                "User-Agent": "ae-hybrid-portfolio-tests/1.0",
                "Accept": "application/json, text/plain, */*",
            }
        )

    def request(
        self,
        method: str,
        path: str,
        *,
        params: dict[str, Any] | None = None,
        data: dict[str, Any] | None = None,
        json: dict[str, Any] | None = None,
        retries: int = 2,
    ) -> ApiResponse:
        """Send an HTTP request with transient-error retries and decode JSON."""
        url = f"{self.base_url}/{path.lstrip('/')}"
        last_response: requests.Response | None = None
        last_error: requests.RequestException | None = None

        for attempt in range(retries + 1):
            try:
                response = self.session.request(
                    method=method.upper(),
                    url=url,
                    params=params,
                    data=data,
                    json=json,
                    timeout=self.timeout,
                )
            except requests.RequestException as exc:
                last_error = exc
                logger.warning(
                    "%s %s attempt %d failed: %s",
                    method.upper(),
                    url,
                    attempt + 1,
                    exc,
                )
                if attempt < retries:
                    time.sleep(0.5 * (attempt + 1))
                    continue
                raise

            last_response = response
            elapsed_ms = round(response.elapsed.total_seconds() * 1000, 2)
            logger.info(
                "%s %s -> HTTP %s (%.2f ms)",
                method.upper(),
                url,
                response.status_code,
                elapsed_ms,
            )

            if response.status_code < 500 and response.text.strip():
                try:
                    parsed = response.json()
                except ValueError as exc:
                    snippet = response.text[:200].replace("\n", " ")
                    raise ValueError(
                        f"Expected JSON from {method.upper()} {url} "
                        f"(HTTP {response.status_code}), got: {snippet!r}"
                    ) from exc

                return ApiResponse(
                    http_status=response.status_code,
                    body=parsed,
                    raw_text=response.text,
                    elapsed_ms=elapsed_ms,
                    headers=response.headers,
                )

            if attempt < retries:
                time.sleep(0.5 * (attempt + 1))

        if last_response is None and last_error is not None:
            raise last_error
        assert last_response is not None
        snippet = last_response.text[:200].replace("\n", " ")
        raise ValueError(
            f"Upstream failure from {method.upper()} {url} "
            f"(HTTP {last_response.status_code}): {snippet!r}"
        )

    def get(self, path: str, *, params: dict[str, Any] | None = None) -> ApiResponse:
        """Send an HTTP GET request."""
        return self.request("GET", path, params=params)

    def post(self, path: str, *, data: dict[str, Any] | None = None) -> ApiResponse:
        """Send an HTTP POST request with form-encoded payload."""
        return self.request("POST", path, data=data)

    def put(self, path: str, *, data: dict[str, Any] | None = None) -> ApiResponse:
        """Send an HTTP PUT request with form-encoded payload."""
        return self.request("PUT", path, data=data)

    def delete(self, path: str, *, data: dict[str, Any] | None = None) -> ApiResponse:
        """Send an HTTP DELETE request with form-encoded payload."""
        return self.request("DELETE", path, data=data)

    def close(self) -> None:
        """Close the underlying HTTP connection pool."""
        self.session.close()
