"""Sensor platform for the slskd integration."""

from __future__ import annotations

from collections.abc import Callable
from dataclasses import dataclass

from homeassistant.components.sensor import (
    SensorDeviceClass,
    SensorEntity,
    SensorEntityDescription,
    SensorStateClass,
)
from homeassistant.const import UnitOfDataRate
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity_platform import AddConfigEntryEntitiesCallback
from homeassistant.helpers.typing import StateType

from . import SlskdConfigEntry
from .api import SlskdData
from .coordinator import SlskdDataUpdateCoordinator
from .entity import SlskdEntity


@dataclass(frozen=True, kw_only=True)
class SlskdSensorEntityDescription(SensorEntityDescription):
    """Describes a slskd sensor entity."""

    value_fn: Callable[[SlskdData], StateType]


SENSORS: tuple[SlskdSensorEntityDescription, ...] = (
    SlskdSensorEntityDescription(
        key="active_downloads",
        translation_key="active_downloads",
        state_class=SensorStateClass.MEASUREMENT,
        icon="mdi:download",
        value_fn=lambda data: data.active_downloads,
    ),
    SlskdSensorEntityDescription(
        key="active_uploads",
        translation_key="active_uploads",
        state_class=SensorStateClass.MEASUREMENT,
        icon="mdi:upload",
        value_fn=lambda data: data.active_uploads,
    ),
    SlskdSensorEntityDescription(
        key="download_speed",
        translation_key="download_speed",
        device_class=SensorDeviceClass.DATA_RATE,
        native_unit_of_measurement=UnitOfDataRate.BYTES_PER_SECOND,
        suggested_unit_of_measurement=UnitOfDataRate.KILOBYTES_PER_SECOND,
        suggested_display_precision=1,
        state_class=SensorStateClass.MEASUREMENT,
        value_fn=lambda data: data.download_speed,
    ),
    SlskdSensorEntityDescription(
        key="upload_speed",
        translation_key="upload_speed",
        device_class=SensorDeviceClass.DATA_RATE,
        native_unit_of_measurement=UnitOfDataRate.BYTES_PER_SECOND,
        suggested_unit_of_measurement=UnitOfDataRate.KILOBYTES_PER_SECOND,
        suggested_display_precision=1,
        state_class=SensorStateClass.MEASUREMENT,
        value_fn=lambda data: data.upload_speed,
    ),
    SlskdSensorEntityDescription(
        key="shared_files",
        translation_key="shared_files",
        state_class=SensorStateClass.MEASUREMENT,
        icon="mdi:file-music",
        value_fn=lambda data: data.shared_files,
    ),
    SlskdSensorEntityDescription(
        key="shared_directories",
        translation_key="shared_directories",
        state_class=SensorStateClass.MEASUREMENT,
        icon="mdi:folder-music",
        value_fn=lambda data: data.shared_directories,
    ),
)


async def async_setup_entry(
    hass: HomeAssistant,
    entry: SlskdConfigEntry,
    async_add_entities: AddConfigEntryEntitiesCallback,
) -> None:
    """Set up slskd sensors from a config entry."""
    coordinator = entry.runtime_data
    async_add_entities(
        SlskdSensorEntity(coordinator, description) for description in SENSORS
    )


class SlskdSensorEntity(SlskdEntity, SensorEntity):
    """Representation of a slskd sensor."""

    entity_description: SlskdSensorEntityDescription

    def __init__(
        self,
        coordinator: SlskdDataUpdateCoordinator,
        description: SlskdSensorEntityDescription,
    ) -> None:
        """Initialize the sensor."""
        super().__init__(coordinator, description.key)
        self.entity_description = description

    @property
    def native_value(self) -> StateType:
        """Return the current sensor value."""
        return self.entity_description.value_fn(self.coordinator.data)
