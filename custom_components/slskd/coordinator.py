"""DataUpdateCoordinator for the slskd integration."""

from __future__ import annotations

from datetime import timedelta
import logging
from typing import TYPE_CHECKING

from homeassistant.core import HomeAssistant
from homeassistant.exceptions import ConfigEntryAuthFailed
from homeassistant.helpers.update_coordinator import DataUpdateCoordinator, UpdateFailed

from .api import SlskdApiClient, SlskdApiError, SlskdAuthError, SlskdData
from .const import CONF_SCAN_INTERVAL, DEFAULT_SCAN_INTERVAL, DOMAIN

if TYPE_CHECKING:
    from . import SlskdConfigEntry

_LOGGER = logging.getLogger(__name__)


class SlskdDataUpdateCoordinator(DataUpdateCoordinator[SlskdData]):
    """Coordinator that polls slskd on a configurable interval."""

    config_entry: SlskdConfigEntry

    def __init__(
        self,
        hass: HomeAssistant,
        config_entry: SlskdConfigEntry,
        api: SlskdApiClient,
    ) -> None:
        """Initialize the coordinator."""
        scan_interval = config_entry.options.get(
            CONF_SCAN_INTERVAL, DEFAULT_SCAN_INTERVAL
        )
        super().__init__(
            hass,
            _LOGGER,
            config_entry=config_entry,
            name=DOMAIN,
            update_interval=timedelta(seconds=scan_interval),
        )
        self.api = api

    async def _async_update_data(self) -> SlskdData:
        """Fetch latest data from the slskd API."""
        try:
            return await self.api.async_get_status()
        except SlskdAuthError as err:
            raise ConfigEntryAuthFailed(
                "Authentication failed while polling slskd"
            ) from err
        except SlskdApiError as err:
            raise UpdateFailed(f"Error communicating with slskd: {err}") from err
