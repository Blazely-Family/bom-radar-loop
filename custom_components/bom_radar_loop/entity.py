"""Shared base for this integration's entities."""

from __future__ import annotations

from homeassistant.helpers.device_registry import DeviceEntryType, DeviceInfo
from homeassistant.helpers.update_coordinator import CoordinatorEntity

from .const import BASE_URL, DOMAIN
from .coordinator import RadarLoopCoordinator


class RadarLoopEntity(CoordinatorEntity[RadarLoopCoordinator]):
    """An entity on the radar's device."""

    _attr_has_entity_name = True

    def __init__(self, coordinator: RadarLoopCoordinator, key: str) -> None:
        super().__init__(coordinator)
        entry = coordinator.config_entry
        self._attr_unique_id = f"{entry.entry_id}_{key}"
        self._attr_device_info = DeviceInfo(
            identifiers={(DOMAIN, entry.entry_id)},
            name=f"BoM radar {entry.title}",
            manufacturer="Bureau of Meteorology",
            model=coordinator.radar,
            entry_type=DeviceEntryType.SERVICE,
            configuration_url=f"{BASE_URL}/products/{coordinator.radar}.loop.shtml",
        )
