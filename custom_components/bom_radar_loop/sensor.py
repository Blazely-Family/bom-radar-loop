"""When BoM published the newest frame in the loop."""

from __future__ import annotations

from datetime import datetime

from homeassistant.components.sensor import SensorDeviceClass, SensorEntity
from homeassistant.const import EntityCategory
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity_platform import AddConfigEntryEntitiesCallback

from . import RadarLoopConfigEntry
from .coordinator import RadarLoopCoordinator
from .entity import RadarLoopEntity


async def async_setup_entry(
    hass: HomeAssistant,
    entry: RadarLoopConfigEntry,
    async_add_entities: AddConfigEntryEntitiesCallback,
) -> None:
    """Add the latest-frame sensor."""
    async_add_entities([LatestFrameSensor(entry.runtime_data)])


class LatestFrameSensor(RadarLoopEntity, SensorEntity):
    """Stops moving if BoM stops publishing."""

    _attr_translation_key = "latest_frame"
    _attr_device_class = SensorDeviceClass.TIMESTAMP
    _attr_entity_category = EntityCategory.DIAGNOSTIC

    def __init__(self, coordinator: RadarLoopCoordinator) -> None:
        super().__init__(coordinator, "latest_frame")

    @property
    def native_value(self) -> datetime | None:
        """The newest frame's time."""
        data = self.coordinator.data
        return data.latest if data else None
