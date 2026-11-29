"""Binary sensor platform for the slskd integration."""

from __future__ import annotations

from collections.abc import Callable
from dataclasses import dataclass

from homeassistant.components.binary_sensor import (
    BinarySensorDeviceClass,
    BinarySensorEntity,
    BinarySensorEntityDescription,
)
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity_platform import AddConfigEntryEntitiesCallback

from . import SlskdConfigEntry
from .api import SlskdData
from .coordinator import SlskdDataUpdateCoordinator
from .entity import SlskdEntity


@dataclass(frozen=True, kw_only=True)
class SlskdBinarySensorEntityDescription(BinarySensorEntityDescription):
    """Describes a slskd binary sensor entity."""

    value_fn: Callable[[SlskdData], bool | None]


BINARY_SENSORS: tuple[SlskdBinarySensorEntityDescription, ...] = (
    SlskdBinarySensorEntityDescription(
        key="server_connected",
        translation_key="server_connected",
        device_class=BinarySensorDeviceClass.CONNECTIVITY,
        value_fn=lambda data: data.is_connected,
    ),
)


async def async_setup_entry(
    hass: HomeAssistant,
    entry: SlskdConfigEntry,
    async_add_entities: AddConfigEntryEntitiesCallback,
) -> None:
    """Set up slskd binary sensors from a config entry."""
    coordinator = entry.runtime_data
    async_add_entities(
        SlskdBinarySensorEntity(coordinator, description)
        for description in BINARY_SENSORS
    )


class SlskdBinarySensorEntity(SlskdEntity, BinarySensorEntity):
    """Representation of a slskd binary sensor."""

    entity_description: SlskdBinarySensorEntityDescription

    def __init__(
        self,
        coordinator: SlskdDataUpdateCoordinator,
        description: SlskdBinarySensorEntityDescription,
    ) -> None:
        """Initialize the binary sensor."""
        super().__init__(coordinator, description.key)
        self.entity_description = description

    @property
    def is_on(self) -> bool | None:
        """Return True if the Soulseek server connection is active."""
        return self.entity_description.value_fn(self.coordinator.data)
