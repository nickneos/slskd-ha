"""Button platform for the slskd integration."""

from __future__ import annotations

import asyncio
from collections.abc import Awaitable, Callable
from dataclasses import dataclass

from homeassistant.components.button import ButtonEntity, ButtonEntityDescription
from homeassistant.const import EntityCategory
from homeassistant.core import HomeAssistant
from homeassistant.exceptions import HomeAssistantError
from homeassistant.helpers.entity_platform import AddConfigEntryEntitiesCallback

from . import SlskdConfigEntry
from .api import SlskdApiClient, SlskdApiError
from .coordinator import SlskdDataUpdateCoordinator
from .entity import SlskdEntity


@dataclass(frozen=True, kw_only=True)
class SlskdButtonEntityDescription(ButtonEntityDescription):
    """Describes a slskd button entity."""

    press_fn: Callable[[SlskdApiClient], Awaitable[None]]
    refresh_delay: float = 0.0


BUTTONS: tuple[SlskdButtonEntityDescription, ...] = (
    SlskdButtonEntityDescription(
        key="rescan_shares",
        translation_key="rescan_shares",
        entity_category=EntityCategory.CONFIG,
        icon="mdi:folder-refresh",
        press_fn=lambda api: api.async_rescan_shares(),
        refresh_delay=2.0,
    ),
    SlskdButtonEntityDescription(
        key="clear_completed_downloads",
        translation_key="clear_completed_downloads",
        entity_category=EntityCategory.CONFIG,
        icon="mdi:broom",
        press_fn=lambda api: api.async_clear_completed_downloads(),
    ),
    SlskdButtonEntityDescription(
        key="clear_completed_uploads",
        translation_key="clear_completed_uploads",
        entity_category=EntityCategory.CONFIG,
        icon="mdi:broom",
        press_fn=lambda api: api.async_clear_completed_uploads(),
    ),
    SlskdButtonEntityDescription(
        key="disconnect_client",
        translation_key="disconnect_client",
        entity_category=EntityCategory.CONFIG,
        icon="mdi:lan-disconnect",
        press_fn=lambda api: api.async_disconnect_client(),
        refresh_delay=1.0,
    ),
    SlskdButtonEntityDescription(
        key="connect_client",
        translation_key="connect_client",
        entity_category=EntityCategory.CONFIG,
        icon="mdi:lan-connect",
        press_fn=lambda api: api.async_connect_client(),
        refresh_delay=3.0,
    ),
)


async def async_setup_entry(
    hass: HomeAssistant,
    entry: SlskdConfigEntry,
    async_add_entities: AddConfigEntryEntitiesCallback,
) -> None:
    """Set up slskd buttons from a config entry."""
    coordinator = entry.runtime_data
    async_add_entities(SlskdButtonEntity(coordinator, description) for description in BUTTONS)


class SlskdButtonEntity(SlskdEntity, ButtonEntity):
    """Representation of a slskd action button."""

    entity_description: SlskdButtonEntityDescription

    def __init__(
        self,
        coordinator: SlskdDataUpdateCoordinator,
        description: SlskdButtonEntityDescription,
    ) -> None:
        """Initialize the button."""
        super().__init__(coordinator, description.key)
        self.entity_description = description

    async def async_press(self) -> None:
        """Handle the button press."""
        try:
            await self.entity_description.press_fn(self.coordinator.api)
        except SlskdApiError as err:
            raise HomeAssistantError(f"Failed to trigger {self.entity_description.key}: {err}") from err

        if self.entity_description.refresh_delay > 0:
            await asyncio.sleep(self.entity_description.refresh_delay)

        await self.coordinator.async_request_refresh()
