"""Base entity for the slskd integration."""

from __future__ import annotations

from homeassistant.helpers.device_registry import DeviceEntryType, DeviceInfo
from homeassistant.helpers.update_coordinator import CoordinatorEntity

from .const import DOMAIN
from .coordinator import SlskdDataUpdateCoordinator


class SlskdEntity(CoordinatorEntity[SlskdDataUpdateCoordinator]):
    """Common base class for all slskd entities."""

    _attr_has_entity_name = True

    def __init__(self, coordinator: SlskdDataUpdateCoordinator, key: str) -> None:
        """Initialize the entity with shared device metadata."""
        super().__init__(coordinator)
        entry = coordinator.config_entry
        self._attr_unique_id = f"{entry.entry_id}_{key}"
        self._attr_device_info = DeviceInfo(
            identifiers={(DOMAIN, entry.entry_id)},
            name="slskd",
            manufacturer="slskd",
            entry_type=DeviceEntryType.SERVICE,
            configuration_url=coordinator.api.base_url,
        )
