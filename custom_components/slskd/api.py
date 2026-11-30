"""Async API client skeleton for slskd.

Implement the slskd HTTP API calls in this module. Keep all network I/O
async using the injected ``aiohttp.ClientSession`` from Home Assistant.
"""

from __future__ import annotations

import asyncio
from dataclasses import dataclass
from http import HTTPStatus
from typing import Any

import aiohttp

from .const import DEFAULT_TIMEOUT


class SlskdApiError(Exception):
    """Base exception for slskd API errors."""


class SlskdConnectionError(SlskdApiError):
    """Raised when the slskd instance cannot be reached or times out."""


class SlskdAuthError(SlskdApiError):
    """Raised when authentication with slskd fails (401/403)."""


@dataclass(slots=True)
class SlskdData:
    """Data returned by the coordinator for all slskd entities."""

    is_connected: bool = False
    active_downloads: int = 0
    active_uploads: int = 0
    download_speed: float = 0.0
    upload_speed: float = 0.0
    shared_files: int = 0
    shared_directories: int = 0


class SlskdApiClient:
    """Async HTTP client for the slskd REST API."""

    def __init__(
        self,
        base_url: str,
        api_key: str,
        session: aiohttp.ClientSession,
        timeout: int = DEFAULT_TIMEOUT,
    ) -> None:
        """Initialize the API client."""
        self.base_url = base_url.rstrip("/")
        self._api_key = api_key
        self._session = session
        self._timeout = timeout

    def _headers(self) -> dict[str, str]:
        """Return request headers for slskd API calls."""
        return {
            "X-API-Key": self._api_key,
            "Accept": "application/json",
        }

    async def _request(
        self,
        method: str,
        path: str,
        *,
        params: dict[str, Any] | None = None,
        json_data: Any = None,
    ) -> Any:
        """Perform an async HTTP request against the slskd API."""
        url = f"{self.base_url}/{path.lstrip('/')}"

        headers = self._headers()
        if json_data is None and method.upper() not in ("GET", "HEAD", "OPTIONS"):
            headers["Content-Type"] = "application/json"

        try:
            async with asyncio.timeout(self._timeout):
                async with self._session.request(
                    method,
                    url,
                    headers=headers,
                    params=params,
                    json=json_data,
                ) as response:
                    if response.status in (
                        HTTPStatus.UNAUTHORIZED,
                        HTTPStatus.FORBIDDEN,
                    ):
                        raise SlskdAuthError(f"Authentication failed with status {response.status}")

                    if response.status >= HTTPStatus.BAD_REQUEST:
                        text = await response.text()
                        raise SlskdApiError(f"Unexpected status {response.status} for {path}: {text}")

                    if response.status == HTTPStatus.NO_CONTENT:
                        return None

                    if response.content_type == "application/json":
                        return await response.json()

                    return await response.text()
        except (TimeoutError, aiohttp.ClientError) as err:
            raise SlskdConnectionError(f"Failed to communicate with slskd at {self.base_url}: {err}") from err

    async def async_validate_connection(self) -> None:
        """Validate URL and API key during config flow setup.

        Raise ``SlskdAuthError`` or ``SlskdConnectionError`` on failure.
        """
        data = await self._request("GET", "/api/v0/application")

        version = data.get("version") if isinstance(data, dict) else None
        if not isinstance(version, dict) or not isinstance(version.get("current"), str):
            raise SlskdApiError(f"Unexpected response from slskd: {data!r}")

    async def async_get_status(self) -> SlskdData:
        """Fetch current slskd status and return a populated SlskdData object.

        Called every 15-30 seconds by DataUpdateCoordinator. Prefer lightweight
        summary endpoints (or ``asyncio.gather`` across a small set of endpoints).
        """

        # 1. Fetch all endpoints concurrently
        app_data, metrics_data, shares_data = await asyncio.gather(
            self._request("GET", "/api/v0/application"),
            self._request("GET", "/api/v0/telemetry/metrics"),
            self._request("GET", "/api/v0/shares"),
        )

        if not (isinstance(app_data, dict) and isinstance(metrics_data, dict) and isinstance(shares_data, dict)):
            raise SlskdApiError("Unexpected non-JSON or malformed response from slskd")

        # 2. Parse the results once they all complete
        if isinstance(app_data.get("server"), dict):
            is_connected = bool(app_data.get("server", {}).get("isConnected", False))
        else:
            is_connected = False

        active_downloads = int(
            self._metric_value(metrics_data, "slskd_transfers_downloads_in_progress_files_current")
            + self._metric_value(metrics_data, "slskd_transfers_downloads_queued_files_current")
        )
        download_speed = self._metric_value(metrics_data, "slskd_transfers_downloads_in_progress_speed_total_current")

        active_uploads = int(
            self._metric_value(metrics_data, "slskd_transfers_uploads_in_progress_files_current")
            + self._metric_value(metrics_data, "slskd_transfers_uploads_queued_files_current")
        )
        upload_speed = self._metric_value(metrics_data, "slskd_transfers_uploads_in_progress_speed_total_current")

        files_count = 0
        dir_count = 0
        for share in shares_data.get("local") or []:
            if share.get("isExcluded"):
                continue
            files_count += share.get("files") or 0
            dir_count += share.get("directories") or 0

        return SlskdData(
            is_connected=is_connected,
            active_downloads=active_downloads,
            active_uploads=active_uploads,
            download_speed=download_speed,
            upload_speed=upload_speed,
            shared_files=files_count,
            shared_directories=dir_count,
        )

    async def async_rescan_shares(self) -> None:
        """Trigger a rescan of shared files/directories in slskd."""
        await self._request("PUT", "/api/v0/shares")

    async def async_clear_completed_downloads(self) -> None:
        """Clear completed downloads in slskd."""
        await self._request("DELETE", "/api/v0/transfers/downloads/all/completed")

    async def async_clear_completed_uploads(self) -> None:
        """Clear completed uploads in slskd."""
        await self._request("DELETE", "/api/v0/transfers/uploads/all/completed")

    async def async_disconnect_client(self) -> None:
        """Clear completed uploads in slskd."""
        await self._request("DELETE", "/api/v0/server")

    async def async_connect_client(self) -> None:
        """Clear completed uploads in slskd."""
        await self._request("PUT", "/api/v0/server")
        

    @staticmethod
    def _metric_value(metrics: dict[str, Any], key: str, default: float = 0.0) -> float:
        metric = metrics.get(key)
        if isinstance(metric, dict):
            samples = metric.get("samples")
            if isinstance(samples, list) and samples and isinstance(samples[0], dict):
                val = samples[0].get("value")
                return float(val) if val is not None else default
        return default
