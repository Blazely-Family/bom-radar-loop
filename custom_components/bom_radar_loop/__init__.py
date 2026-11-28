"""BoM radar loop: an animated Bureau of Meteorology radar loop as a camera.

Home Assistant fetches the frames, so panels without internet still get a
moving radar.
"""

from __future__ import annotations

from homeassistant.config_entries import ConfigEntry
from homeassistant.const import Platform
from homeassistant.core import HomeAssistant

from .coordinator import RadarLoopCoordinator

PLATFORMS = [Platform.CAMERA, Platform.SENSOR]

type RadarLoopConfigEntry = ConfigEntry[RadarLoopCoordinator]


async def async_setup_entry(hass: HomeAssistant, entry: RadarLoopConfigEntry) -> bool:
    """Set up one radar."""
    coordinator = RadarLoopCoordinator(hass, entry)
    await coordinator.async_config_entry_first_refresh()
    entry.runtime_data = coordinator
    entry.async_on_unload(entry.add_update_listener(_async_options_updated))
    await hass.config_entries.async_forward_entry_setups(entry, PLATFORMS)
    return True


async def async_unload_entry(hass: HomeAssistant, entry: RadarLoopConfigEntry) -> bool:
    """Unload one radar."""
    return await hass.config_entries.async_unload_platforms(entry, PLATFORMS)


async def _async_options_updated(hass: HomeAssistant, entry: RadarLoopConfigEntry) -> None:
    """Rebuild with the new frame count, speed and interval."""
    await hass.config_entries.async_reload(entry.entry_id)
